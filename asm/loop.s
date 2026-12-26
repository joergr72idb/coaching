; B10, program 3: a loop. Writes 0, 1, 2 ... 15 to $0600-$060F.
        .export start
        .segment "CODE"
start:  ldx     #0              ; X = 0: the counter
loop:   txa                     ; A = X
        sta     $0600,x         ; store at $0600 + X
        inx                     ; X = X + 1
        cpx     #16             ; compare X with 16 (sets the flags, changes nothing else)
        bne     loop            ; not equal (Z = 0): go back
        brk
