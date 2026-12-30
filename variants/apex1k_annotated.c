/*
 * Apex1K — Annotated Human-Readable Edition
 * Exact algorithmic equivalent of ../apex1k.c (1,023 raw bytes / 1,009 non-ws)
 *
 * Piece encoding (bit 3 = White 8, bit 4 = Black 16; low 3 bits = type):
 *   0 = empty
 *   1 = White Pawn   (9)
 *   2 = Black Pawn   (18)
 *   3 = Knight       (11 / 19)
 *   4 = King         (12 / 20)
 *   5 = Bishop       (13 / 21)
 *   6 = Rook         (14 / 22)
 *   7 = Queen        (15 / 23)
 *
 * Board representation: 0x88 (128 bytes; square is off-board iff (sq & 0x88) != 0)
 */
#include <stdio.h>

#define F(i, a, b) for (int i = a; i < (b); i++)

char b[128], l[9], f, X, r, S = 8;

/*
 * Negamax Alpha-Beta Search with:
 * - 7-ply Quiescence Search (d > -7)
 * - Reverse Futility Pruning (d < 4 && e - d*22 >= B)
 * - Check-safe Null Move Pruning (d > 2 && e >= B, R = 3 -> d - 4)
 * - Futility Pruning (e + d*22 > a)
 * - 3-Pass MVV Move Ordering (z=0: high captures, z=1: pawn caps/promos, z=2: quiet)
 * - Late Move Reduction on quiet moves (d - 1 - z/2)
 * - 1-unit PeSTO material + exact rank capture-PST + symmetric 2D PST
 */
int D(int a, int B, int e, int d, int S) {
    int u, t, h, x, v, p, s;

    /* Quiescence stand-pat (d < 1) OR RFP + Null Move Pruning (d >= 1) */
    a = d < 1
        ? (e > a ? e : a)
        : (d < 4 & e - d * 22 >= B ||
           d > 2 & e >= B && -D(-B, 1 - B, -e, d - 4, S ^ 24) >= B)
            ? B
            : a;

    /* Pass z: 0 = high captures, 1 = low captures / promos, 2 = quiet moves (unless FP) */
    F(z, 0, (d > -7) * 2 + (e + d * 22 > a))
    /* Instant beta-cutoff via loop bound: (a < B) << 7 is 128 while a < B, else 0 */
    F(q, 0, (a < B) << 7)
    if (u = b[q], t = u & 7, u & S)
        /* Per-piece direction slice in the 17-byte vector */
        F(i, " 3090150"[t], " 63A8598"[t])
        for (h = "RQS132ACR!#04PTac"[i - 48] - 66, x = q; !((x += h) & 136); ) {
            /* Stop on friendly piece or illegal pawn move (diag empty / straight occupied) */
            if ((v = b[x]) & S || t < 3 & ~h + !v)
                break;

            /* Pseudo-legal king capture = instant mate score */
            if (v % 8 == 4)
                return 800 + d;

            /* Pawn promotion flag (rank 1 or 8: x % 56 < 8 on all 64 0x88 squares) */
            p = t < 3 & x % 56 < 8;

            /* 3-pass MVV filter */
            if (z == (v ? v % 8 < 3 : 2 - p)) {
                b[q] = 0;
                b[x] = u | p * 7; /* Promote pawn to Queen (type 7) */

                /* Incremental eval:
                 * - Material: " ))@ BR~"[v%8] - 32  =>  {0, 9, 9, 32, 0, 34, 50, 94}
                 * - Promo bonus: p * 85  (Q - P = 94 - 9)
                 * - Exact rank capture-PST removal: (v ? x ^ (S - 8) * 14 : 0)
                 * - Symmetric rank delta: (x - q + 8 >> 4) * (S * 4 - 48)
                 * - Center-file parabola: (x % 8 - q % 8) * (7 - x % 8 - q % 8) * 5
                 * - Piece multiplier: King = -1 (corner safety), Queen = 0, others = +1
                 */
                s = -D(
                    -B, -a,
                    -(e + " ))@ BR~"[v % 8] - 32 + p * 85
                      + ((v ? x ^ (S - 8) * 14 : 0)
                         + (t - 4 ? t < 7 : -1)
                           * ((x - q + 8 >> 4) * (S * 4 - 48)
                              + (x % 8 - q % 8) * (7 - x % 8 - q % 8) * 5)) / 12),
                    d - 1 - z / 2,
                    S ^ 24
                );

                b[q] = u;
                b[x] = v;

                if (s > a && (a = s, d > 10))
                    f = q, X = x, r = p;
            }

            /* Stop ray on capture, non-sliders (N/K), or non-double-push pawns */
            if (v || t < 5 && (t > 2 | h & 1 | q / 32 % 3 | x - q - h))
                break;
        }

    return a;
}

int main(void) {
    int u;
    /* Initialize starting position */
    F(i, 0, 8)
        b[i] = 8 + (b[i + 112] = "63574536"[i] - 40),
        b[i + 16] = 18,
        b[i + 96] = 9;

    /* 4-char console loop: "e2e4\n" plays opponent move; "\n" searches and prints reply */
    for (; fgets(l, 9, stdin); fflush(0)) {
        if (*l > 96)
            f = *l - l[1] * 16 + 799,
            X = l[2] - l[3] * 16 + 799,
            r = l[4] > 96;
        else
            D(-999, 999, 0, 11, S),
            printf("%c%d%c%d%s\n", 97 + f % 8, 8 - f / 16, 97 + X % 8, 8 - X / 16, "q" + !r);

        u = b[f];
        /* En passant capture cleanup */
        if (u % 8 < 3 & X - f & !b[X])
            b[X ^ 16] = 0;
        /* Castling rook transfer */
        if (u % 8 == 4 & !(X + f & 17))
            b[f + X >> 1] = S | 6,
            b[X * 7 - f * 3 >> 2] = 0;

        b[X] = u | r * 7;
        b[f] = 0;
        S ^= 24;
    }
    return 0;
}
