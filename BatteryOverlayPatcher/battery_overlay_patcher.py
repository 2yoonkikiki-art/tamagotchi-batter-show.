from __future__ import annotations

import hashlib
from dataclasses import dataclass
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
RESET_ORIG = bytes.fromhex("45f2a440c1f60000002101807047")
RESET_SHORT = bytes.fromhex("002101807047")
FONT_HEADER = bytes.fromhex("000000000701000208080000010111100000180098000000")
XIP_SCAN_END = 0x110000
CODE_FMT_GAP = 0x300
FMT_USED = 0x48
LANG = {
    "ko": {"title":"NEW TAMAGOTCHI PARDISE · 배터리 패처","subtitle":"ROM 배터리 아이콘, 잔량, 전압을 설정하고 새 BIN으로 저장하세요.","files":"ROM 파일","input":"입력 ROM","output":"출력 ROM","browse":"찾기…","save":"저장 위치…","items":"표시 항목","voltage":"전압 (V)","percent":"배터리 퍼센트 (%)","icon":"배터리 아이콘","shape":"모양과 위치","color":"색상","auto":"자동 (배터리 잔량)","preview":"미리 보기 (샘플 잔량 61%)","compat":"지원되는 16 MiB Paradise 계열 ROM을 자동 탐지합니다. 고급 모드에서 정보 확인 및 부분 읽기·쓰기를 할 수 있습니다.","make":"배터리 표시 BIN 만들기","advanced":"고급 모드…","language":"언어","status":"원본 ROM을 선택하면 출력 파일 이름을 자동으로 제안합니다.","need":"표시 항목을 하나 이상 선택하세요.","position":"위치","preview_color":"색상 미리보기","window":"고급 ROM 도구","info":"ROM 정보","read":"범위 읽기","write":"부분 쓰기","offset":"오프셋 (hex)","length":"길이 (hex)","bytes":"바이트 (hex, 공백 구분)","readbtn":"읽기","writebtn":"새 파일로 부분 쓰기","dest":"출력 파일","choose":"찾기…","preserve":"원본 파일은 그대로 둡니다. 쓰기 결과는 새 BIN 파일로 저장하세요.","select":"ROM을 먼저 선택하세요.","unknown":"아직 인식되지 않는 ROM 레이아웃입니다."},
    "en": {"title":"NEW TAMAGOTCHI PARDISE · Battery Patcher","subtitle":"Set the ROM battery icon, level, and voltage, then save a new BIN.","files":"ROM files","input":"Input ROM","output":"Output ROM","browse":"Browse…","save":"Save as…","items":"Overlay items","voltage":"Voltage (V)","percent":"Battery percent (%)","icon":"Battery icon","shape":"Style and position","color":"Color","auto":"Auto (battery level)","preview":"Preview (sample level 61%)","compat":"Automatically detects supported 16 MiB Paradise ROM layouts. Use Advanced for ROM info and partial read/write.","make":"Create battery overlay BIN","advanced":"Advanced…","language":"Language","status":"Choose a ROM to suggest an output filename.","need":"Select at least one overlay item.","position":"Position","preview_color":"Color preview","window":"Advanced ROM tools","info":"ROM information","read":"Read range","write":"Partial write","offset":"Offset (hex)","length":"Length (hex)","bytes":"Bytes (hex, space separated)","readbtn":"Read","writebtn":"Write range to new file","dest":"Output file","choose":"Browse…","preserve":"The input ROM stays unchanged. Partial writes are saved to a new BIN file.","select":"Select a ROM first.","unknown":"This ROM layout is not recognized yet."}
}
LANGUAGES = {
    "한국어":"ko", "English":"en", "Español":"es", "Français":"fr", "Português":"pt", "Русский":"ru", "Deutsch":"de", "Italiano":"it", "Polski":"pl", "Українська":"uk", "Română":"ro", "Nederlands":"nl", "Ελληνικά":"el", "Čeština":"cs", "Svenska":"sv", "Magyar":"hu", "Беларуская":"be", "Српски":"sr", "Hrvatski":"hr", "Български":"bg", "Dansk":"da", "Suomi":"fi", "Slovenčina":"sk", "Norsk":"no", "Shqip":"sq",
    "中文（普通话）":"zh", "粵語":"yue", "吴语":"wuu", "閩南語":"nan", "晋语":"cjy", "客家話":"hak", "日本語":"ja", "Bahasa Indonesia":"id", "Bahasa Melayu":"ms", "Tiếng Việt":"vi", "ไทย":"th", "မြန်မာ":"my", "Filipino":"fil", "Basa Jawa":"jv", "Basa Sunda":"su", "ភាសាខ្មែរ":"km", "ລາວ":"lo",
    "हिन्दी":"hi", "বাংলা":"bn", "اردو":"ur", "ਪੰਜਾਬੀ":"pa", "मराठी":"mr", "తెలుగు":"te", "தமிழ்":"ta", "ગુજરાતી":"gu", "भोजपुरी":"bho", "ಕನ್ನಡ":"kn", "മലയാളം":"ml", "ଓଡ଼ିଆ":"or", "मैथिली":"mai", "سنڌي":"sd", "नेपाली":"ne", "සිංහල":"si",
    "العربية":"ar", "فارسی":"fa", "Türkçe":"tr", "پښتو":"ps", "Kurdî":"ku", "Oʻzbekcha":"uz", "Azərbaycanca":"az", "Қазақша":"kk", "עברית":"he", "ქართული":"ka", "Kiswahili":"sw", "Hausa":"ha", "Yorùbá":"yo", "Igbo":"ig", "አማርኛ":"am", "Afaan Oromoo":"om", "isiZulu":"zu", "Soomaali":"so", "Fulfulde":"ff", "isiXhosa":"xh", "Malagasy":"mg", "Ikinyarwanda":"rw"
}


@dataclass(frozen=True)
class RomProfile:
    name: str
    reset_off: int
    reset_xip: int
    reset_len: int
    render_xip: int
    count_addr: int
    font_base: int
    pixel_offset: int
    code_off: int
    code_xip: int
    fmt_off: int
    fmt_xip: int
    free_end: int

PALETTES = {
    "Red": (2, "#ef2d3d"),
    "Orange": (3, "#f98719"),
    "Yellow": (1, "#ffda00"),
    "Green": (4, "#27c180"),
    "White": (7, "#ffffff"),
}


def _color_code(mode: str, suffix: str) -> str:
    if mode not in ("Auto (battery level)", "자동 (배터리 잔량)"):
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
                   color_mode: str, x: int, y: int,
                   fmt_xip: int, render_xip: int) -> tuple[str, str]:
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
            f"    bl 0x{render_xip:08X}",
        ]
        icon_table = "lit_icon_table: .word " + ", ".join(
            f"0x{fmt_xip + 0x20 + state * 8:08X}" for state in range(5)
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
            f"    bl 0x{render_xip:08X}",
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


def detect_profile(data: bytearray) -> RomProfile:
    if len(data) != ROM_SIZE:
        raise ValueError(f"16 MiB ROM required; got {len(data):,} bytes")
    font_hits = []
    start = 0
    while (pos := data.find(FONT_HEADER, start)) >= 0:
        font_hits.append(pos)
        start = pos + 1
    if len(font_hits) != 1:
        raise ValueError("Could not uniquely identify a supported ROM font layout.")
    font_base = font_hits[0]
    pixel_offset = int.from_bytes(data[font_base + 20:font_base + 22], "little")
    if pixel_offset != 0x98:
        raise ValueError("Unsupported font tile layout.")

    variants = ((RESET_ORIG, 14, 0x180054A4, "Neon Planets v0.3.33 family"),
                (RESET_SHORT, 6, 0x18005D28, "Paradise regional family"))
    found = []
    for sig, sig_len, count_addr, name in variants:
        hits, at = [], 0
        while (pos := data.find(sig, at, XIP_SCAN_END)) >= 0:
            if 0x70000 <= pos < XIP_SCAN_END:
                hits.append(pos)
            at = pos + 1
        if len(hits) >= 2 and (sig == RESET_ORIG or data[hits[1] + sig_len:hits[1] + sig_len + 2] == bytes.fromhex("2DE9")):
            hook = hits[0]
            render_off = hits[1] + sig_len
            found.append((hook, sig_len, count_addr, name, render_off))
    if not found:
        raise ValueError("ROM hook signature is unknown; this ROM is not supported yet.")
    # The long reset signature contains the short one at an offset; prefer it.
    hook, reset_len, count_addr, name, render_off = max(found, key=lambda item: item[1])
    render_xip = XIP_BASE + render_off - XIP_BIAS
    glyph_end = font_base + pixel_offset + 0x1C0 * 16
    # Find erased flash after glyph data, before the cartridge's main data region.
    code_off = (glyph_end + 3) & ~3
    while code_off + CODE_FMT_GAP + FMT_USED <= XIP_SCAN_END:
        if all(b == 0xFF for b in data[code_off:code_off + CODE_FMT_GAP + FMT_USED]):
            break
        code_off += 4
    else:
        raise ValueError("No safe erased ROM region was found for the patch.")
    return RomProfile(name, hook, XIP_BASE + hook - XIP_BIAS, reset_len,
                      render_xip, count_addr, font_base, pixel_offset,
                      code_off, XIP_BASE + code_off - XIP_BIAS,
                      code_off + CODE_FMT_GAP,
                      XIP_BASE + code_off + CODE_FMT_GAP - XIP_BIAS,
                      code_off + CODE_FMT_GAP + FMT_USED)


def find_free_glyph_run(data: bytearray, profile: RomProfile, count: int) -> int:
    # The game's UTF-8 path maps U+3040..U+30FF to glyph slots 0x100..0x1BF.
    first, last = 0x100, 0x1BF
    for base in range(first, last - count + 2):
        start = profile.font_base + profile.pixel_offset + base * 16
        end = start + count * 16
        if end <= len(data) and not any(data[start:end]):
            return base
    raise ValueError("아이콘용 빈 글리프 10개를 찾지 못했습니다. 이 ROM에서는 아이콘 옵션을 사용할 수 없습니다.")


def validate_rom(data: bytearray) -> RomProfile:
    return detect_profile(data)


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
    profile = validate_rom(data)
    source = TEMPLATE.read_text(encoding="utf-8")
    draw_body, icon_table = make_draw_body(show_voltage, show_percent, show_icon, color_mode, x, y,
                                           profile.fmt_xip, profile.render_xip)
    source = source.replace("@@DRAW_BODY@@", draw_body)
    source = source.replace("@@ICON_TABLE@@", icon_table)
    source = source.replace("0x180054A4", f"0x{profile.count_addr:08X}")
    source = source.replace("0x100A7800", f"0x{profile.fmt_xip:08X}")
    encoded, _ = Ks(KS_ARCH_ARM, KS_MODE_THUMB).asm(source, addr=profile.code_xip)
    payload = bytes(encoded)
    if not payload or len(payload) > CODE_FMT_GAP:
        raise ValueError("생성된 패치 코드가 ROM의 빈 공간에 들어가지 않습니다.")
    branch, _ = Ks(KS_ARCH_ARM, KS_MODE_THUMB).asm(f"b.w 0x{profile.code_xip:X}", addr=profile.reset_xip)
    fmt = b"%s\0"
    data[profile.code_off:profile.code_off + len(payload)] = payload
    data[profile.reset_off:profile.reset_off + 4] = bytes(branch)
    data[profile.fmt_off:profile.fmt_off + len(fmt)] = fmt

    if show_icon:
        glyph_base = find_free_glyph_run(data, profile, 10)
        for i, tile in enumerate(make_icon_tiles()):
            pos = profile.font_base + profile.pixel_offset + (glyph_base + i) * 16
            data[pos:pos + 16] = tile
        first_cp = 0x3040 + glyph_base - 0x100
        for state in range(5):
            glyphs = (chr(first_cp + state * 2) + chr(first_cp + state * 2 + 1)).encode("utf-8") + b"\0"
            pos = profile.fmt_off + 0x20 + state * 8
            data[pos:pos + len(glyphs)] = glyphs

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_name(output_path.name + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(output_path)
    digest = hashlib.sha256(data).hexdigest()
    return len(payload), digest


class PatcherApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.lang = tk.StringVar(value="한국어")
        self.profile: RomProfile | None = None
        root.title("NEW TAMAGOTCHI PARDISE · Battery Patcher")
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
        self.status_var = tk.StringVar(value=LANG["ko"]["status"])
        self._build_ui()
        self._refresh_preview()

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=14)
        main.pack(fill="both", expand=True)
        header = ttk.Frame(main); header.pack(fill="x")
        self.title_lbl = ttk.Label(header, text="", font=("Segoe UI", 16, "bold")); self.title_lbl.pack(side="left", anchor="w")
        self.lang_box = ttk.Combobox(header, textvariable=self.lang, values=tuple(LANGUAGES), state="readonly", width=19); self.lang_box.pack(side="right")
        self.lang_box.bind("<<ComboboxSelected>>", lambda _e: self._localize())
        self.subtitle_lbl = ttk.Label(main, text=""); self.subtitle_lbl.pack(anchor="w", pady=(2, 12))

        self.files = ttk.LabelFrame(main, text="", padding=10)
        files = self.files
        files.pack(fill="x")
        self.input_lbl = ttk.Label(files, text=""); self.input_lbl.grid(row=0, column=0, sticky="w")
        ttk.Entry(files, textvariable=self.rom_var).grid(row=0, column=1, sticky="ew", padx=8)
        self.browse_btn = ttk.Button(files, text="", command=self._browse_rom); self.browse_btn.grid(row=0, column=2)
        self.output_lbl = ttk.Label(files, text=""); self.output_lbl.grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Entry(files, textvariable=self.output_var).grid(row=1, column=1, sticky="ew", padx=8, pady=(8, 0))
        self.save_btn = ttk.Button(files, text="", command=self._browse_output); self.save_btn.grid(row=1, column=2, pady=(8, 0))
        files.columnconfigure(1, weight=1)

        self.options = ttk.LabelFrame(main, text="", padding=10)
        options = self.options
        options.pack(fill="x", pady=(12, 0))
        self.checks = [ttk.Checkbutton(options, text="", variable=v, command=self._refresh_preview) for v in (self.v_var,self.pct_var,self.icon_var)]
        for check in self.checks: check.pack(side="left", padx=(0, 16))

        self.settings = ttk.LabelFrame(main, text="", padding=10)
        settings = self.settings
        settings.pack(fill="x", pady=(12, 0))
        self.color_lbl = ttk.Label(settings, text=""); self.color_lbl.grid(row=0, column=0, sticky="w")
        self.colors_box = ttk.Combobox(settings, textvariable=self.color_var, values=[], state="readonly", width=24)
        self.colors_box.grid(row=0, column=1, sticky="w", padx=8)
        ttk.Label(settings, text="X").grid(row=0, column=2, padx=(18, 4))
        ttk.Spinbox(settings, from_=0, to=112, textvariable=self.x_var, width=5, command=self._refresh_preview).grid(row=0, column=3)
        ttk.Label(settings, text="Y").grid(row=0, column=4, padx=(12, 4))
        ttk.Spinbox(settings, from_=0, to=120, textvariable=self.y_var, width=5, command=self._refresh_preview).grid(row=0, column=5)
        self.color_var.trace_add("write", lambda *_: self._refresh_preview())
        for v in (self.v_var, self.pct_var, self.icon_var, self.x_var, self.y_var):
            v.trace_add("write", lambda *_: self._refresh_preview())

        self.preview = ttk.LabelFrame(main, text="", padding=10)
        preview = self.preview
        preview.pack(fill="x", pady=(12, 0))
        self.canvas = tk.Canvas(preview, width=600, height=125, bg="#22252b", highlightthickness=0)
        self.canvas.pack(fill="x")

        self.compat_lbl = ttk.Label(main, text="", foreground="#555", wraplength=620); self.compat_lbl.pack(anchor="w", pady=(10, 0))
        buttons = ttk.Frame(main); buttons.pack(fill="x", pady=(12, 0))
        self.advanced_btn = ttk.Button(buttons, text="", command=self._advanced); self.advanced_btn.pack(side="left")
        self.make_btn = ttk.Button(buttons, text="", command=self._patch); self.make_btn.pack(side="right")
        ttk.Label(main, textvariable=self.status_var, wraplength=620, foreground="#333").pack(anchor="w", pady=(8, 0))
        self._localize()

    def _localize(self) -> None:
        locale = LANGUAGES.get(self.lang.get(), "en")
        t = LANG["ko" if locale == "ko" else "en"]
        self.root.title(t["title"]); self.title_lbl.configure(text=t["title"]); self.subtitle_lbl.configure(text=t["subtitle"])
        self.files.configure(text=t["files"]); self.input_lbl.configure(text=t["input"]); self.output_lbl.configure(text=t["output"])
        self.browse_btn.configure(text=t["browse"]); self.save_btn.configure(text=t["save"])
        self.options.configure(text=t["items"])
        for check,key in zip(self.checks,("voltage","percent","icon")): check.configure(text=t[key])
        self.settings.configure(text=t["shape"]); self.color_lbl.configure(text=t["color"])
        vals=[t["auto"],*PALETTES.keys()]; self.colors_box.configure(values=vals)
        if self.color_var.get() in ("Auto (battery level)","자동 (배터리 잔량)",""): self.color_var.set(t["auto"])
        self.preview.configure(text=t["preview"]); self.compat_lbl.configure(text=t["compat"])
        self.advanced_btn.configure(text=t["advanced"]); self.make_btn.configure(text=t["make"])

    def _browse_rom(self) -> None:
        path = filedialog.askopenfilename(title="원본 ROM 선택", filetypes=[("BIN ROM", "*.bin"), ("All files", "*.*")])
        if not path:
            return
        self.rom_var.set(path)
        p = Path(path)
        self.output_var.set(str(p.with_name(p.stem + "_battery.bin")))
        try:
            self.profile = detect_profile(bytearray(p.read_bytes()))
            self.status_var.set(f"{self.profile.name} · hook 0x{self.profile.reset_off:X} · font 0x{self.profile.font_base:X}")
        except Exception as exc:
            self.profile = None
            self.status_var.set(str(exc))

    def _browse_output(self) -> None:
        path = filedialog.asksaveasfilename(title="수정 ROM 저장", defaultextension=".bin", filetypes=[("BIN ROM", "*.bin")])
        if path:
            self.output_var.set(path)

    def _advanced(self) -> None:
        locale = LANGUAGES.get(self.lang.get(), "en")
        t = LANG["ko" if locale == "ko" else "en"]
        win = tk.Toplevel(self.root); win.title(t["window"]); win.geometry("720x570")
        frame = ttk.Frame(win, padding=12); frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=t["info"], font=("Segoe UI", 12, "bold")).pack(anchor="w")
        rom_text = self.rom_var.get().strip(); info = ""
        if rom_text and Path(rom_text).is_file():
            raw = Path(rom_text).read_bytes()
            try:
                pr = detect_profile(bytearray(raw))
                info = f"{pr.name}\nSize: {len(raw):,} bytes\nSHA-256: {hashlib.sha256(raw).hexdigest()}\nHook: 0x{pr.reset_off:X} · renderer: 0x{pr.render_xip:X}\nFont: 0x{pr.font_base:X} · patch space: 0x{pr.code_off:X}"
            except Exception as exc: info = str(exc)
        else: info = t["select"]
        info_box = tk.Text(frame, height=6, wrap="word"); info_box.pack(fill="x", pady=(4,10)); info_box.insert("1.0", info); info_box.configure(state="disabled")
        readbox = ttk.LabelFrame(frame, text=t["read"], padding=8); readbox.pack(fill="both", expand=True)
        top = ttk.Frame(readbox); top.pack(fill="x")
        off_var, len_var = tk.StringVar(value="0"), tk.StringVar(value="100")
        ttk.Label(top, text=t["offset"]).pack(side="left"); ttk.Entry(top, textvariable=off_var, width=14).pack(side="left", padx=(4,12))
        ttk.Label(top, text=t["length"]).pack(side="left"); ttk.Entry(top, textvariable=len_var, width=10).pack(side="left", padx=4)
        out = tk.Text(readbox, height=9, wrap="none"); out.pack(fill="both", expand=True, pady=6)
        def read_range():
            try:
                src=Path(self.rom_var.get().strip()).read_bytes(); off=int(off_var.get().strip(),16); length=int(len_var.get().strip(),16)
                if off<0 or length<1 or length>0x10000 or off+length>len(src): raise ValueError("Range is outside the ROM or exceeds 64 KiB.")
                chunk=src[off:off+length]
                rows=[]
                for i in range(0,len(chunk),16):
                    line=chunk[i:i+16]; asc=''.join(chr(b) if 32<=b<127 else '.' for b in line)
                    rows.append(f"{off+i:08X}  {' '.join(f'{b:02X}' for b in line):47}  {asc}")
                out.delete("1.0","end"); out.insert("1.0","\n".join(rows))
            except Exception as exc: messagebox.showerror("Read failed",str(exc),parent=win)
        ttk.Button(top, text=t["readbtn"], command=read_range).pack(side="right")
        writebox=ttk.LabelFrame(frame,text=t["write"],padding=8); writebox.pack(fill="x",pady=(10,0))
        ttk.Label(writebox,text=t["bytes"]).pack(anchor="w")
        bytes_var=tk.StringVar(); ttk.Entry(writebox,textvariable=bytes_var).pack(fill="x",pady=4)
        dest_var=tk.StringVar(value=self.output_var.get())
        ttk.Label(writebox,text=t["dest"]).pack(anchor="w"); ttk.Entry(writebox,textvariable=dest_var).pack(fill="x",pady=4)
        ttk.Label(writebox,text=t["preserve"],foreground="#555").pack(anchor="w")
        def partial_write():
            try:
                src_path=Path(self.rom_var.get().strip()); dst=Path(dest_var.get().strip()); off=int(off_var.get().strip(),16)
                payload=bytes.fromhex(bytes_var.get())
                if not payload or len(payload)>0x10000: raise ValueError("Enter between 1 byte and 64 KiB of hex data.")
                src=bytearray(src_path.read_bytes())
                if off<0 or off+len(payload)>len(src): raise ValueError("Write range is outside the ROM.")
                if dst.resolve()==src_path.resolve(): raise ValueError("Choose a new output file so the source ROM is preserved.")
                src[off:off+len(payload)]=payload; dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(src)
                messagebox.showinfo("Done",f"Wrote {len(payload)} bytes at 0x{off:X} to a new file.\n{dst}",parent=win)
            except Exception as exc: messagebox.showerror("Write failed",str(exc),parent=win)
        ttk.Button(writebox,text=t["writebtn"],command=partial_write).pack(anchor="e",pady=(4,0))

    def _preview_color(self) -> str:
        if self.color_var.get() in ("Auto (battery level)", "자동 (배터리 잔량)"):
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
            loc = LANGUAGES.get(self.lang.get(), "en"); t = LANG["ko" if loc == "ko" else "en"]
            c.create_text(15, 30, anchor="nw", text=t["need"], fill="#dddddd", font=("Segoe UI", 10))
        loc = LANGUAGES.get(self.lang.get(), "en"); t = LANG["ko" if loc == "ko" else "en"]
        c.create_text(20, 92, anchor="w", text=f"{t['position']}: X={self.x_var.get()}  Y={self.y_var.get()}    {t['preview_color']}", fill="#c7c9ce", font=("Segoe UI", 9))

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
                "Auto (battery level)" if self.color_var.get() in ("자동 (배터리 잔량)", "Auto (battery level)") else self.color_var.get(),
                int(self.x_var.get()), int(self.y_var.get()),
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
