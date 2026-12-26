; P3: the sample program in assembly. Fills the screen 4 times (A, B, C, D), a new border colour
; for each pass, and measures the time with the OS clock - like P1 (BASIC) and P2 (C).
; At the end the screen is cleared and the time is shown in hex: jiffies, 1/50 s on a PAL Atari.
        .export start
        .segment "CODE"
SAVMSC  = $58                   ; two bytes: where the text screen starts
RTCLOK  = $12                   ; the OS clock: $12 $13 $14, $14 counts up every frame
COLOR4  = $02C8                 ; border colour (BASIC: POKE 712)
ptr     = $80                   ; two free bytes in page zero
pass    = $82                   ; the pass, 1 to 4
time    = $83                   ; two bytes: the result

start:  lda     #0              ; the clock to 0 (BASIC: POKE 20,0:POKE 19,0)
        sta     RTCLOK+2
        sta     RTCLOK+1
        lda     #1
        sta     pass
next:   lda     pass            ; border colour: pass * 16 + 6
        asl                     ; 4 shifts left = times 16
        asl
        asl
        asl
        ora     #6
        sta     COLOR4
        lda     pass            ; the screen code: pass + 32 (A, B, C, D)
        clc
        adc     #32
        jsr     fill
        inc     pass
        lda     pass
        cmp     #5              ; after pass 4: done
        bne     next

        lda     RTCLOK+2        ; read the clock: low byte, high byte
        sta     time
        lda     RTCLOK+1
        sta     time+1

        lda     #0              ; clear the screen: fill it with screen code 0 (a space)
        jsr     fill
        lda     SAVMSC          ; ptr = start of the screen again
        sta     ptr
        lda     SAVMSC+1
        sta     ptr+1
        lda     time+1          ; show the time: high byte first
        jsr     puthex
        lda     time
        jsr     puthex
done:   jmp     done

; fill: write A into all 960 bytes of the screen (40 x 24). 960 = 3 x 256 + 192.
; Changes X, Y and ptr; A stays.
fill:   ldx     SAVMSC          ; ptr = start of the screen
        stx     ptr
        ldx     SAVMSC+1
        stx     ptr+1
        ldx     #3              ; 3 whole pages of 256 bytes
        ldy     #0
page:   sta     (ptr),y
        iny
        bne     page            ; 256 times, until Y wraps round to 0
        inc     ptr+1           ; the next page
        dex
        bne     page
rest:   sta     (ptr),y         ; and the last 192 bytes
        iny
        cpy     #192
        bne     rest
        rts

; puthex: show A as two hex digits at ptr, move ptr on by 2 (from B10's hex.s)
puthex: pha
        lsr
        lsr
        lsr
        lsr
        tay
        lda     digits,y
        ldy     #0
        sta     (ptr),y
        pla
        and     #$0F
        tay
        lda     digits,y
        ldy     #1
        sta     (ptr),y
        clc
        lda     ptr
        adc     #2
        sta     ptr
        bcc     :+
        inc     ptr+1
:       rts

digits: .byte   $10,$11,$12,$13,$14,$15,$16,$17,$18,$19   ; screen codes of 0-9
        .byte   $21,$22,$23,$24,$25,$26                   ; A-F
