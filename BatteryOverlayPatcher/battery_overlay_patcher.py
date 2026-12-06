from __future__ import annotations

import hashlib
import struct
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

try:
    from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB
except ImportError:  # shown as a friendly GUI message below
    Ks = None


APP_DIR = Path(__file__).resolve().parent
TEMPLATE = APP_DIR / "battery_payload_template.S"
ROM_SIZE = 0x1000000
XIP_BASE = 0x10000000
XIP_BIAS = 0x11000
RESET_XIP = 0x1007B9EC
RESET_OFF = RESET_XIP - XIP_BASE + XIP_BIAS
RESET_ORIG = bytes.fromhex("45f2a440c1f60000002101807047")
CODE_XIP = 0x100A7400
CODE_OFF = CODE_XIP - XIP_BASE + XIP_BIAS
FMT_XIP = 0x100A7800
FMT_OFF = FMT_XIP - XIP_BASE + XIP_BIAS
FREE_START, FREE_END = 0xB8300, 0xB89C8
FONT_BASE = 0xB0C68

PALETTES = {
    "Red": (2, "#ef2d3d"),
    "Orange": (3, "#f98719"),
    "Yellow": (1, "#ffda00"),
    "Green": (4, "#27c180"),
    "White": (7, "#ffffff"),
}


def _color_code(mode: str, suffix: str) -> str:
    if mode != "Auto (battery level)":
        idx = PALETTES[mode][0]
        return f"    movs r2, #{idx}\n"
    return f"""    ldr r0, [sp, #8]
    cmp r0, #15
    bcc color_red_{suffix}
    cmp r0, #35
    bcc color_orange_{suffix}
    cmp r0, #60
    bcc color_yellow_{suffix}
    movs r2, #4
    b color_ready_{suffix}
color_yellow_{suffix}:
    movs r2, #1
    b color_ready_{suffix}
color_orange_{suffix}:
    movs r2, #3
    b color_ready_{suffix}
color_red_{suffix}:
    movs r2, #2
color_ready_{suffix}:
"""


def make_draw_body(show_voltage: bool, show_percent: bool, show_icon: bool,
                   color_mode: str, x: int, y: int) -> tuple[str, str]:
    """Return Thumb assembly for the frame draw and icon pointer table."""
    lines = [
        "    ldr r4, lit_scratch",
        "    ldr r6, [r4, #4]          @ cached millivolts",
        "    mov r5, r6",
        "    adds r7, r4, #12         @ 12-byte temporary text buffer",
    ]
    if show_voltage:
        lines += [
            "    movs r1, #0",
            "    ldr r0, lit_mv1000",
            "volts_loop:",
            "    cmp r5, r0",
            "    bcc volts_done",
            "    subs r5, r5, r0",
            "    adds r1, #1",
            "    b volts_loop",
            "volts_done:",
            "    adds r1, #0x30",
            "    strb r1, [r7, #0]",
            "    movs r1, #0x2e",
            "    strb r1, [r7, #1]",
            "    movs r2, #0",
            "    ldr r0, lit_mv10",
            "hundredths_loop:",
            "    cmp r5, r0",
            "    bcc hundredths_split",
            "    subs r5, r5, r0",
            "    adds r2, #1",
            "    b hundredths_loop",
            "hundredths_split:",
            "    movs r3, #0",
            "tens_loop:",
            "    cmp r2, #10",
            "    bcc tenths_done",
            "    subs r2, #10",
            "    adds r3, #1",
            "    b tens_loop",
            "tenths_done:",
            "    adds r3, #0x30",
            "    strb r3, [r7, #2]",
            "    adds r2, #0x30",
            "    strb r2, [r7, #3]",
            "    movs r1, #0x56",
            "    strb r1, [r7, #4]",
        ]
        if show_percent:
            lines += ["    movs r1, #0x20", "    strb r1, [r7, #5]"]
        else:
            lines += ["    movs r1, #0", "    strb r1, [r7, #5]"]

    # Percent is used for text, the icon fill, and automatic color selection.
    lines += [
        "    mov r6, r4",
        "    ldr r6, [r6, #4]",
        "    ldr r0, lit_3000",
        "    cmp r6, r0",
        "    bhs pct_full",
        "    ldr r0, lit_2200",
        "    cmp r6, r0",
        "    bls pct_empty",
        "    subs r6, r6, r0",
        "    lsrs r6, r6, #3",
        "    b pct_ready",
        "pct_full:",
        "    movs r6, #100",
        "    b pct_ready",
        "pct_empty:",
        "    movs r6, #0",
        "pct_ready:",
        "    str r6, [sp, #8]",
    ]

    if show_percent:
        pos = 6 if show_voltage else 0
        lines += [
            "    cmp r6, #100",
            "    beq pct_three",
            "    cmp r6, #10",
            "    bhs pct_two",
            "    adds r0, r7, #0",
        ]
        # Single-digit values are compact: `7%`, not `07%`.
        lines += [
            f"    adds r0, #{pos}",
            "    mov r1, r6",
            "    adds r1, #0x30",
            "    strb r1, [r0, #0]",
            "    movs r1, #0x25",
            "    strb r1, [r0, #1]",
            "    movs r1, #0",
            "    strb r1, [r0, #2]",
            "    b pct_text_done",
            "pct_two:",
            "    movs r0, #0",
            "pct_tens_loop:",
            "    cmp r6, #10",
            "    bcc pct_two_done",
            "    subs r6, #10",
            "    adds r0, #1",
            "    b pct_tens_loop",
            "pct_two_done:",
        ]
        # r0 is still the tens counter here; preserve it before forming the address.
        lines += [
            "    mov r1, r0",
            "    adds r1, #0x30",
            "    adds r3, r7, #0",
            f"    adds r3, #{pos}",
            "    strb r1, [r3, #0]",
            "    mov r1, r6",
            "    adds r1, #0x30",
            "    strb r1, [r3, #1]",
            "    movs r1, #0x25",
            "    strb r1, [r3, #2]",
            "    movs r1, #0",
            "    strb r1, [r3, #3]",
            "    b pct_text_done",
            "pct_three:",
            "    adds r0, r7, #0",
            f"    adds r0, #{pos}",
            "    movs r1, #0x31",
            "    strb r1, [r0, #0]",
            "    movs r1, #0x30",
            "    strb r1, [r0, #1]",
            "    strb r1, [r0, #2]",
            "    movs r1, #0x25",
            "    strb r1, [r0, #3]",
            "    movs r1, #0",
            "    strb r1, [r0, #4]",
            "pct_text_done:",
        ]
    elif show_voltage:
        lines += ["    movs r1, #0", "    strb r1, [r7, #5]"]

    icon_table = ""
    if show_icon:
        # Choose 0/1/2/3/4 filled bars; the 5 icon pairs are stored at FMT+0x20.
        lines += [
            "    ldr r0, [sp, #8]",
            "    cmp r0, #15",
            "    bcc icon_state0",
            "    cmp r0, #35",
            "    bcc icon_state1",
            "    cmp r0, #60",
            "    bcc icon_state2",
            "    cmp r0, #80",
            "    bcc icon_state3",
            "    movs r6, #4",
            "    b icon_state_ready",
            "icon_state0:",
            "    movs r6, #0",
            "    b icon_state_ready",
            "icon_state1:",
            "    movs r6, #1",
            "    b icon_state_ready",
            "icon_state2:",
            "    movs r6, #2",
            "    b icon_state_ready",
            "icon_state3:",
            "    movs r6, #3",
            "icon_state_ready:",
            "    ldr r1, lit_icon_table",
            "    lsls r2, r6, #2",
            "    ldr r1, [r1, r2]",
            "    str r1, [sp]",
        ]
        lines += _color_code(color_mode, "icon").splitlines()
        lines += [
            f"    movs r0, #{x}",
            f"    movs r1, #{y}",
            "    movs r3, #0",
            "    bl 0x1007B8D4",
        ]
        icon_table = "lit_icon_table: .word " + ", ".join(
            f"0x{FMT_XIP + 0x20 + state * 8:08X}" for state in range(5)
        )

    if show_voltage or show_percent:
        text_x = x + (20 if show_icon else 0)
        lines += [
            "    ldr r1, lit_str_fmt",
            "    str r1, [sp]",
            "    str r7, [sp, #4]",
        ]
        lines += _color_code(color_mode, "text").splitlines()
        lines += [
            f"    movs r0, #{text_x}",
            f"    movs r1, #{y}",
            "    movs r3, #0",
            "    bl 0x1007B8D4",
        ]
    lines += ["    add sp, #12", "    pop {r4, r5, r6, r7, pc}"]
    return "\n".join(lines) + "\n", icon_table


def pack_icon_tile(pixels: list[list[int]], tx: int) -> bytes:
    out = bytearray()
    for y in range(8):
        for x0 in range(tx * 8, tx * 8 + 8, 4):
            value = 0
            for x in range(x0, x0 + 4):
                value = (value << 2) | (pixels[y][x] & 3)
            out.append(value)
    return bytes(out)


def make_icon_tiles() -> list[bytes]:
    tiles: list[bytes] = []
    for filled in range(5):
        px = [[0] * 16 for _ in range(8)]
        # Tiny 16x8 battery: outlined case, four bars, and a side terminal.
        for y in range(8):
            for x in range(13):
                if (x == 0 or x == 12) and (y == 0 or y == 7):
                    continue
                px[y][x] = 1
        for y in range(1, 7):
            for x in range(1, 12):
                px[y][x] = 2
        for y in range(2, 6):
            for bar, start in enumerate((2, 5, 8, 10)):
                for x in range(start, start + 2):
                    px[y][x] = 3 if bar < filled else 2
        for y in (3, 4):
            for x in range(13, 16):
                px[y][x] = 1
        tiles.extend((pack_icon_tile(px, 0), pack_icon_tile(px, 1)))
    return tiles


def find_free_glyph_run(data: bytearray, count: int) -> int:
    # The game's UTF-8 path maps U+3040..U+30FF to glyph slots 0x100..0x1BF.
    pixel_offset = int.from_bytes(data[FONT_BASE + 20:FONT_BASE + 22], "little")
    first, last = 0x100, 0x1BF
    for base in range(first, last - count + 2):
        start = FONT_BASE + pixel_offset + base * 16
        end = start + count * 16
        if end <= len(data) and not any(data[start:end]):
            return base
    raise ValueError("아이콘용 빈 글리프 10개를 찾지 못했습니다. 이 ROM에서는 아이콘 옵션을 사용할 수 없습니다.")


def validate_rom(data: bytearray) -> None:
    if len(data) != ROM_SIZE:
        raise ValueError(f"16 MiB ROM이 아닙니다. 파일 크기: {len(data):,} bytes")
    current = bytes(data[RESET_OFF:RESET_OFF + len(RESET_ORIG)])
    if current != RESET_ORIG:
        raise ValueError("지원하지 않는 ROM이거나 이미 패치된 ROM입니다. 원본 Neon Planets ROM을 선택해 주세요.")
    gap = data[FREE_START:FREE_END]
    if not (all(x == 0xFF for x in gap) or all(x == 0x00 for x in gap)):
        raise ValueError("ROM의 패치 공간이 비어 있지 않습니다. 이 ROM 버전은 아직 지원하지 않습니다.")
    hdr = data[FONT_BASE:FONT_BASE + 24]
    if (len(hdr) != 24 or hdr[5] != 1 or
            int.from_bytes(hdr[6:8], "little") != 512 or hdr[8:10] != b"\x08\x08" or
            int.from_bytes(hdr[20:22], "little") != 0x98):
        raise ValueError("ROM의 글꼴 구조가 예상한 Neon Planets 형식과 다릅니다.")


def build_rom(input_path: Path, output_path: Path, show_voltage: bool,
              show_percent: bool, show_icon: bool, color_mode: str,
              x: int, y: int) -> tuple[int, str]:
    if Ks is None:
        raise RuntimeError("Keystone이 필요합니다. requirements.txt의 설치 방법을 확인해 주세요.")
    if not (show_voltage or show_percent or show_icon):
        raise ValueError("전압, 퍼센트, 배터리 아이콘 중 하나 이상을 선택해 주세요.")
    max_x = 28 if show_icon and (show_voltage or show_percent) else (112 if show_icon else 48)
    if not 0 <= x <= max_x or not 0 <= y <= 120:
        raise ValueError(f"위치 범위가 화면을 벗어납니다. X는 0~{max_x}, Y는 0~120이어야 합니다.")
    if input_path.resolve() == output_path.resolve():
        raise ValueError("출력 파일은 입력 ROM과 다른 이름으로 저장해야 합니다.")

    data = bytearray(input_path.read_bytes())
    validate_rom(data)
    source = TEMPLATE.read_text(encoding="utf-8")
    draw_body, icon_table = make_draw_body(show_voltage, show_percent, show_icon, color_mode, x, y)
    source = source.replace("@@DRAW_BODY@@", draw_body)
    source = source.replace("@@ICON_TABLE@@", icon_table)
    encoded, _ = Ks(KS_ARCH_ARM, KS_MODE_THUMB).asm(source, addr=CODE_XIP)
    payload = bytes(encoded)
    if not payload or CODE_OFF + len(payload) > FMT_OFF:
        raise ValueError("생성된 패치 코드가 ROM의 빈 공간에 들어가지 않습니다.")
    branch, _ = Ks(KS_ARCH_ARM, KS_MODE_THUMB).asm(f"b.w 0x{CODE_XIP:X}", addr=RESET_XIP)
    fmt = b"%s\0"
    data[CODE_OFF:CODE_OFF + len(payload)] = payload
    data[RESET_OFF:RESET_OFF + 4] = bytes(branch)
    data[FMT_OFF:FMT_OFF + len(fmt)] = fmt

    if show_icon:
        glyph_base = find_free_glyph_run(data, 10)
        pixel_offset = int.from_bytes(data[FONT_BASE + 20:FONT_BASE + 22], "little")
        for i, tile in enumerate(make_icon_tiles()):
            pos = FONT_BASE + pixel_offset + (glyph_base + i) * 16
            data[pos:pos + 16] = tile
        first_cp = 0x3040 + glyph_base - 0x100
        for state in range(5):
            glyphs = (chr(first_cp + state * 2) + chr(first_cp + state * 2 + 1)).encode("utf-8") + b"\0"
            pos = FMT_OFF + 0x20 + state * 8
            data[pos:pos + len(glyphs)] = glyphs

    if FREE_START > CODE_OFF or FREE_END < FMT_OFF + 0x48:
        raise ValueError("ROM gap bounds are inconsistent.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_name(output_path.name + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(output_path)
    digest = hashlib.sha256(data).hexdigest()
    return len(payload), digest


class PatcherApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("Neon Planets Battery Overlay Patcher")
        root.geometry("660x620")
        root.minsize(620, 560)
        self.rom_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.v_var = tk.BooleanVar(value=True)
        self.pct_var = tk.BooleanVar(value=True)
        self.icon_var = tk.BooleanVar(value=True)
        self.color_var = tk.StringVar(value="Auto (battery level)")
        self.x_var = tk.IntVar(value=2)
        self.y_var = tk.IntVar(value=2)
        self.status_var = tk.StringVar(value="원본 ROM을 선택하면 출력 파일 이름을 자동으로 제안합니다.")
        self._build_ui()
        self._refresh_preview()

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=14)
        main.pack(fill="both", expand=True)
        ttk.Label(main, text="Neon Planets 배터리 표시 패처", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(main, text="ROM을 열고 표시 항목을 고른 뒤 새 BIN 파일로 저장하세요.").pack(anchor="w", pady=(2, 12))

        files = ttk.LabelFrame(main, text="ROM 파일", padding=10)
        files.pack(fill="x")
        ttk.Label(files, text="입력 ROM").grid(row=0, column=0, sticky="w")
        ttk.Entry(files, textvariable=self.rom_var).grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Button(files, text="찾기…", command=self._browse_rom).grid(row=0, column=2)
        ttk.Label(files, text="출력 ROM").grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Entry(files, textvariable=self.output_var).grid(row=1, column=1, sticky="ew", padx=8, pady=(8, 0))
        ttk.Button(files, text="저장 위치…", command=self._browse_output).grid(row=1, column=2, pady=(8, 0))
        files.columnconfigure(1, weight=1)

        options = ttk.LabelFrame(main, text="표시할 항목", padding=10)
        options.pack(fill="x", pady=(12, 0))
        for label, var in (("전압 (V)", self.v_var), ("배터리 퍼센트 (%)", self.pct_var), ("배터리 아이콘", self.icon_var)):
            ttk.Checkbutton(options, text=label, variable=var, command=self._refresh_preview).pack(side="left", padx=(0, 16))

        settings = ttk.LabelFrame(main, text="모양과 위치", padding=10)
        settings.pack(fill="x", pady=(12, 0))
        ttk.Label(settings, text="색상").grid(row=0, column=0, sticky="w")
        colors = ["Auto (battery level)", *PALETTES.keys()]
        ttk.Combobox(settings, textvariable=self.color_var, values=colors, state="readonly", width=24).grid(row=0, column=1, sticky="w", padx=8)
        ttk.Label(settings, text="X").grid(row=0, column=2, padx=(18, 4))
        ttk.Spinbox(settings, from_=0, to=112, textvariable=self.x_var, width=5, command=self._refresh_preview).grid(row=0, column=3)
        ttk.Label(settings, text="Y").grid(row=0, column=4, padx=(12, 4))
        ttk.Spinbox(settings, from_=0, to=120, textvariable=self.y_var, width=5, command=self._refresh_preview).grid(row=0, column=5)
        self.color_var.trace_add("write", lambda *_: self._refresh_preview())
        for v in (self.v_var, self.pct_var, self.icon_var, self.x_var, self.y_var):
            v.trace_add("write", lambda *_: self._refresh_preview())

        preview = ttk.LabelFrame(main, text="미리 보기 (샘플 잔량 61%)", padding=10)
        preview.pack(fill="x", pady=(12, 0))
        self.canvas = tk.Canvas(preview, width=600, height=125, bg="#22252b", highlightthickness=0)
        self.canvas.pack(fill="x")

        ttk.Label(main, text="호환: 16 MiB Neon Planets ROM (글꼴과 패치 공간이 확인되는 버전).\n아이콘은 ROM의 빈 8×8 글리프 타일을 이용해 추가합니다.", foreground="#555").pack(anchor="w", pady=(10, 0))
        ttk.Button(main, text="배터리 표시 BIN 만들기", command=self._patch).pack(anchor="e", pady=(12, 0))
        ttk.Label(main, textvariable=self.status_var, wraplength=620, foreground="#333").pack(anchor="w", pady=(8, 0))

    def _browse_rom(self) -> None:
        path = filedialog.askopenfilename(title="원본 ROM 선택", filetypes=[("BIN ROM", "*.bin"), ("All files", "*.*")])
        if not path:
            return
        self.rom_var.set(path)
        p = Path(path)
        self.output_var.set(str(p.with_name(p.stem + "_battery.bin")))

    def _browse_output(self) -> None:
        path = filedialog.asksaveasfilename(title="수정 ROM 저장", defaultextension=".bin", filetypes=[("BIN ROM", "*.bin")])
        if path:
            self.output_var.set(path)

    def _preview_color(self) -> str:
        if self.color_var.get() == "Auto (battery level)":
            return "#27c180"
        return PALETTES[self.color_var.get()][1]

    def _refresh_preview(self) -> None:
        if not hasattr(self, "canvas"):
            return
        c = self.canvas
        c.delete("all")
        color = self._preview_color()
        px, py = 20, 34
        if self.icon_var.get():
            c.create_rectangle(px + 3, py, px + 54, py + 27, outline=color, width=3)
            c.create_rectangle(px + 54, py + 8, px + 61, py + 19, fill=color, outline=color)
            for i in range(4):
                left = px + 8 + i * 11
                c.create_rectangle(left, py + 5, left + 6, py + 22, fill=color if i < 2 else "#ffffff", outline="")
            px += 76
        parts = []
        if self.v_var.get():
            parts.append("2.69V")
        if self.pct_var.get():
            parts.append("61%")
        if parts:
            c.create_text(px, py + 14, anchor="w", text=" ".join(parts), fill=color, font=("Segoe UI", 12, "bold"))
        if not parts and not self.icon_var.get():
            c.create_text(15, 30, anchor="nw", text="표시 항목을 하나 이상 선택하세요.", fill="#dddddd", font=("Segoe UI", 10))
        c.create_text(20, 92, anchor="w", text=f"위치: X={self.x_var.get()}  Y={self.y_var.get()}    색상 미리보기", fill="#c7c9ce", font=("Segoe UI", 9))

    def _patch(self) -> None:
        rom = Path(self.rom_var.get().strip())
        out_text = self.output_var.get().strip()
        if not rom.is_file():
            messagebox.showerror("파일을 선택해 주세요", "읽을 원본 ROM 파일을 선택해 주세요.")
            return
        if not out_text:
            messagebox.showerror("저장 위치를 정해 주세요", "수정 ROM의 저장 위치를 선택해 주세요.")
            return
        if Ks is None:
            messagebox.showerror("필요한 모듈이 없습니다", "터미널에서 `py -3 -m pip install -r requirements.txt`를 실행해 주세요.")
            return
        try:
            length, digest = build_rom(
                rom, Path(out_text), self.v_var.get(), self.pct_var.get(), self.icon_var.get(),
                self.color_var.get(), int(self.x_var.get()), int(self.y_var.get()),
            )
        except Exception as exc:
            messagebox.showerror("ROM을 만들지 못했습니다", str(exc))
            self.status_var.set(f"오류: {exc}")
            return
        self.status_var.set(f"완료: {out_text}\n패치 코드 {length} bytes · SHA-256 {digest}")
        messagebox.showinfo("완료", f"배터리 표시 ROM을 만들었습니다.\n\n{out_text}")


def main() -> None:
    root = tk.Tk()
    if Ks is None:
        root.withdraw()
        messagebox.showerror("Keystone이 필요합니다", "명령 프롬프트에서 다음을 실행한 뒤 다시 열어 주세요.\n\npy -3 -m pip install -r requirements.txt")
        root.destroy()
        return
    PatcherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
