; B10, program 5: a subroutine, the stack, and 16-bit maths.
; Adds two 16-bit numbers and shows the result in hex on the screen.
        .export start
        .segment "CODE"
SAVMSC  = $58
ptr     = $80                   ; two free bytes in page zero: where the next character goes

start:  lda     SAVMSC          ; ptr = start of the screen
        sta     ptr
        lda     SAVMSC+1
        sta     ptr+1

        clc                     ; 16 bits = two bytes: first the low bytes ...
        lda     num1
        adc     num2
        sta     sum
        lda     num1+1          ; ... then the high bytes, with the carry from the low ones
        adc     num2+1
        sta     sum+1

        lda     sum+1           ; show the high byte first, then the low byte
        jsr     puthex
        lda     sum
        jsr     puthex
done:   jmp     done

; puthex: show A as two hex digits at ptr, move ptr on by 2. Changes A and Y.
puthex: pha                     ; keep a copy of A on the stack
        lsr                     ; shift right 4 times: the high nibble moves down
        lsr
        lsr
        lsr
        tay
        lda     digits,y        ; its screen code
        ldy     #0
        sta     (ptr),y
        pla                     ; A again, as it was
        and     #$0F            ; the low nibble
        tay
        lda     digits,y
        ldy     #1
        sta     (ptr),y
        clc                     ; ptr = ptr + 2
        lda     ptr
        adc     #2
        sta     ptr
        bcc     :+
        inc     ptr+1
:       rts                     ; back to after the JSR

digits: .byte   $10,$11,$12,$13,$14,$15,$16,$17,$18,$19   ; screen codes of 0-9
        .byte   $21,$22,$23,$24,$25,$26                   ; A-F
num1:   .word   $1987           ; .word stores little-endian: 87 19
num2:   .word   $0039
sum:    .word   0
