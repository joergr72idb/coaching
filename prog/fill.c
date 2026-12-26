/* P2: fill the screen 4 times, like the BASIC program (P1), and print the jiffies it took */
#include <stdio.h>
#include <peekpoke.h>

int main(void)
{
    unsigned char *screen = *(unsigned char **)88;   /* SAVMSC: where the screen starts */
    unsigned char p;
    unsigned int i, t;

    POKE(20, 0); POKE(19, 0);                         /* the clock to 0 */
    for (p = 1; p <= 4; ++p) {
        POKE(712, p * 16 + 6);                        /* border colour */
        for (i = 0; i < 960; ++i)
            screen[i] = p + 32;                       /* screen code: A, B, C, D */
    }
    t = PEEK(19) * 256 + PEEK(20);
    putchar(125);                                     /* clear the screen */
    printf("%u\n", t);
    for (;;)
        ;
}
