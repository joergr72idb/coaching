; B10, program 2: what the flags say. Step with G and watch P after each ADC.
        .export start
        .segment "CODE"
start:  clc
        lda     #$FF
        adc     #$01            ; 255 + 1: what is A, which flags?
        clc
        lda     #$7F
        adc     #$01            ; 127 + 1: as unsigned 128, as signed ... ?
        sec
        lda     #$05
        sbc     #$07            ; 5 - 7 (SEC first: no borrow)
        brk
