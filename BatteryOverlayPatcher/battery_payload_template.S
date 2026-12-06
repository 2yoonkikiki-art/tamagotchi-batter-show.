@ Neon Planets in-game battery overlay, Thumb-1 payload.
@ Assembled at XIP 0x100A7400 (file 0xB8400) and patched over the
@ text-buffer reset routine at XIP 0x1007B9EC (file 0x8C9EC).
@
@ The payload uses the game text renderer at 0x1007B8D4:
@   r0 = x, r1 = y, r2 = colour (0..15), r3 = alignment
@   [sp]   = format string (0x100A7800)
@   [sp+4] = first vararg (battery percent)
@
@ The scratch area is 0x1801BF00: +0 counter, +4 cached percent,
@ +8 magic 0x42415431.  The gap after the text buffer and before
@ the next global at 0x1801BF18 is 0x1C bytes, so this fits.

.syntax unified
.thumb
.global reset_hook
reset_hook:
    push {r4, r5, r6, r7, lr}
    sub sp, #12

    @ Reset game text-command count every frame.
    ldr r0, lit_count
    movs r1, #0
    strh r1, [r0]

    @ Cache only the millivolt reading; redraw continuously.
    ldr r4, lit_scratch
    ldr r0, [r4, #8]
    ldr r1, lit_magic
    cmp r0, r1
    bne first_sample
    ldr r0, [r4]
    adds r0, #1
    str r0, [r4]
    cmp r0, #16
    bcc use_cache
    movs r0, #0
    str r0, [r4]
    bl read_battery
    str r1, [r4, #4]
    b draw
first_sample:
    movs r0, #0
    str r0, [r4]
    bl read_battery
    str r1, [r4, #4]
    ldr r1, lit_magic
    str r1, [r4, #8]
    b draw
use_cache:
    ldr r5, [r4, #4]
draw:
@@DRAW_BODY@@

read_battery:
    push {r4, r5, r6, lr}

    @ enable SAR ADC clock (0x45000100 bit 12)
    ldr r0, lit_clk
    ldr r1, [r0]
    ldr r2, lit_1000
    orrs r1, r2
    str r1, [r0]

    @ SAR ADC at 0x4003A000, channel 4
    ldr r4, lit_adc
    ldr r1, [r4]
    ldr r2, lit_e000
    bics r1, r2
    ldr r2, lit_8000
    orrs r1, r2
    str r1, [r4]
    ldr r1, [r4, #4]
    orrs r1, r2
    str r1, [r4, #4]

    movs r5, #0                @ sum
    movs r6, #8                @ 8 conversions
adc_loop:
    ldr r1, [r4, #4]
    movs r2, #1
    orrs r1, r2
    str r1, [r4, #4]
    ldr r2, lit_timeout
wait_loop:
    ldr r1, [r4, #4]
    movs r3, #2
    tst r1, r3
    bne adc_done
    subs r2, #1
    bne wait_loop
    movs r0, #0
    movs r5, #0
    movs r6, #0
    b adc_exit
adc_done:
    ldr r1, [r4, #8]
    lsrs r1, r1, #6
    ldr r2, lit_03ff
    ands r1, r2
    adds r5, r5, r1
    subs r6, #1
    bne adc_loop

    @ mv = sum * 3300 / 8192
    ldr r0, lit_3300
    muls r5, r0
    lsrs r5, r5, #13
    mov r6, r5                @ preserve actual mV for the caller

    @ pct = clamp((mv - 2200) / 8, 0, 100)
    ldr r3, lit_3000
    cmp r5, r3
    bhs mv_full
    ldr r3, lit_2200
    cmp r5, r3
    bls mv_empty
    subs r5, r5, r3
    lsrs r0, r5, #3
    b adc_exit
mv_full:
    movs r0, #100
    b adc_exit
mv_empty:
    movs r0, #0
adc_exit:
    @ clear SAR ADC IRQ 9, then return mV in r1
    ldr r1, lit_nvic
    ldr r2, lit_0200
    str r2, [r1]
    mov r1, r6
    pop {r4, r5, r6, pc}

.align 2
lit_count:   .word 0x180054A4
lit_scratch: .word 0x1801BF00
lit_magic:   .word 0x54504142
lit_str_fmt: .word 0x100A7800
@@ICON_TABLE@@
lit_mv1000: .word 1000
lit_mv10:   .word 10
lit_adc:     .word 0x4003A000
lit_clk:     .word 0x45000100
lit_nvic:    .word 0xE000E280
lit_timeout: .word 0x0000FFFF
lit_3300:    .word 3300
lit_3000:    .word 3000
lit_2200:    .word 2200
lit_1000:    .word 0x1000
lit_e000:    .word 0xE000
lit_8000:    .word 0x8000
lit_03ff:    .word 0x3FF
lit_0200:    .word 0x200
