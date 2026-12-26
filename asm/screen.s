; B10, program 4: on the screen. Colours through the OS's shadow registers, text straight into
; screen memory. The OS keeps the screen's address in SAVMSC ($58/$59).
        .export start
        .segment "CODE"
SAVMSC  = $58                   ; two bytes: where the text screen starts (little-endian)
COLOR2  = $02C6                 ; background colour of the text screen
COLOR4  = $02C8                 ; border colour

start:  lda     #$94            ; colour: hue 9 (blue), brightness 4
        sta     COLOR2
        lda     #$34            ; hue 3 (red-orange), brightness 4
        sta     COLOR4
        ldy     #0
copy:   lda     text,y          ; the next screen code
        beq     done            ; 0 = end of text
        sta     (SAVMSC),y      ; screen memory + Y
        iny
        bne     copy
done:   jmp     done            ; stay here forever (so the screen stays)

; screen codes, not ATASCII: "A" is $21, not $41 (the Atari's internal character order)
text:   .byte   $28, $25, $2C, $2C, $2F, $00     ; H E L L O, then the end marker 0
