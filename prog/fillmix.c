/* P3: C for the frame, assembly for the loop (prog/fillfn.s). Build: tools/a8.sh shot prog/fillmix.c+prog/fillfn.s 300 */
#include <stdio.h>
#include <peekpoke.h>

void __fastcall__ fill(unsigned char code);           /* in fillfn.s */

int main(void)
{
    unsigned char p;
    unsigned int t;

    POKE(20, 0); POKE(19, 0);
    for (p = 1; p <= 4; ++p) {
        POKE(712, p * 16 + 6);
        fill(p + 32);
    }
    t = PEEK(19) * 256 + PEEK(20);
    putchar(125);
    printf("%u\n", t);
    for (;;)
        ;
}
