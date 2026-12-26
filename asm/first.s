; B10, program 1: the program from B5, section 5 - now for real.
        .export start
        .segment "CODE"
start:  lda     #$05            ; A = 5
        clc                     ; carry = 0
        adc     #$03            ; A = A + 3 + carry
        sta     $0600           ; store A at $0600
        brk                     ; stop: the monitor opens
