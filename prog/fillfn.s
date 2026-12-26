; P3: the fill loop as a C function:  void __fastcall__ fill(unsigned char code);
; __fastcall__: the (last) argument arrives in A. ptr1 is cc65's scratch pointer in page zero.
        .export _fill
        .importzp ptr1
SAVMSC  = $58
_fill:  ldx     SAVMSC
        stx     ptr1
        ldx     SAVMSC+1
        stx     ptr1+1
        ldx     #3
        ldy     #0
page:   sta     (ptr1),y
        iny
        bne     page
        inc     ptr1+1
        dex
        bne     page
rest:   sta     (ptr1),y
        iny
        cpy     #192
        bne     rest
        rts
