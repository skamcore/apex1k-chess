# ♟️ Apex1K-Raw — A ~1,680 CCRL Chess Engine in 1,023 Raw Bytes of C

**🇬🇧 English** | **[🇷🇺 Русский](README.ru.md)**

**Apex1K-Raw (`v35`)** is a standalone, zero-dependency C chess engine that fits in **1,023 raw uncompressed bytes** (**1,009 non-whitespace characters** — 248 characters smaller than *Toledo Nanochess*), yet plays at **~1,660–1,680 CCRL** (**1,774 ± 79 Elo** against Stockfish `UCI_LimitStrength`, with verified wins against **Stockfish 2100** and **0 illegal moves** across 286+ FIDE-refereed games).

> Also included in [`variants/`](variants/): a bit-identical **1,007-byte** standard-C version (`#include<stdio.h>`) and an extreme **970-byte** (`955` non-ws) `getchar()` golf version — **302 non-ws bytes smaller than Toledo Nanochess**.

---

## The Entire Engine (1,023 Raw Bytes)

```c
#include<stdio.h>
#define F(i,a,b) for(int i=a;i<(b);i++)
char b[128],l[9],f,X,r,S=8;D(a,B,e,d,S){int u,t,h,x,v,p,s;a=d<1?e>a?e:a:d<4&e-d*22>=B||d>2&e>=B&&-D(-B,1-B,-e,d-4,S^24)>=B?B:a;F(z,0,(d>-7)*2+(e+d*22>a))F(q,0,(a<B)<<7)if(u=b[q],t=u&7,u&S)F(i," 3090150"[t]," 63A8598"[t])for(h="RQS132ACR!#04PTac"[i-48]-66,x=q;!((x+=h)&136);){if((v=b[x])&S||t<3&~h+!v)break;if(v%8==4)return 800+d;p=t<3&x%56<8;if(z==(v?v%8<3:2-p))b[q]=0,b[x]=u|p*7,s=-D(-B,-a,-(e+" ))@ BR~"[v%8]-32+p*85+((v?x^(S-8)*14:0)+(t-4?t<7:-1)*((x-q+8>>4)*(S*4-48)+(x%8-q%8)*(7-x%8-q%8)*5))/12),d-1-z/2,S^24),b[q]=u,b[x]=v,s>a&&(a=s,d>10)&&(f=q,X=x,r=p);if(v||t<5&&(t>2|h&1|q/32%3|x-q-h))break;}return a;}main(u){F(i,0,8)b[i]=8+(b[i+112]="63574536"[i]-40),b[i+16]=18,b[i+96]=9;for(;fgets(l,9,stdin);fflush(0)){if(*l>96)f=*l-l[1]*16+799,X=l[2]-l[3]*16+799,r=l[4]>96;else D(-999,999,0,11,S),printf("%c%d%c%d%s\n",97+f%8,8-f/16,97+X%8,8-X/16,"q"+!r);u=b[f];if(u%8<3&X-f&!b[X])b[X^16]=0;if(u%8==4&!(X+f&17))b[f+X>>1]=S|6,b[X*7-f*3>>2]=0;b[X]=u|r*7;b[f]=0;S^=24;}}
```

Want to read how every single expression works? See the fully commented version in [`variants/apex1k_annotated.c`](variants/apex1k_annotated.c).

---

## Verified Benchmarks (`ill = 0` Everywhere)

All matches were adjudicated by **Stockfish FIDE Referee** (100% legal move validation, checkmate, stalemate, 3-fold repetition, 50-move rule, insufficient material) across color-paired opening books.

### 1. Weight-Class Comparison (1 KB & 2 KB Legends)

| Engine | Size (non-ws / raw) | Estimated CCRL | Notes |
|---|---:|---:|---|
| 1K ZX Chess (1982) | 672 B (Z80) | ~850–900 | Historical 1 KB pioneer |
| Kilobyte's Gambit | ~1,024 B | ~1,100 | Classic 1 KB engine |
| Toledo Nanochess | 1,257 B non-ws | ~1,150–1,250 | Famous C chess golf benchmark |
| **Apex1K-Raw v35 (this repo)** | **1,009 non-ws / 1,023 raw** | **~1,660–1,680** | **15.0% (90g) vs 2 KB Micro-Max 4.8** |
| *Apex1K-Raw (golfed)* | *955 non-ws / 970 raw* | *~1,660–1,680* | *Bit-identical to `v35` (`variants/apex1k_970b.c`)* |
| Micro-Max 4.8 (2 KB class) | 1,961 non-ws | ~1,940–2,002 | 2 KB legend with full TT + ID |

### 2. Direct Head-to-Head Results

| Opponent | Games | Score (W-D-L) | Win % | Elo / Perf | Illegal Moves |
|---|---:|---:|---:|---:|---:|
| **Micro-Max 4.8** (`umax4_8w`, 2 KB, `--cs-b 360`) | 90 | `0W - 27D - 63L` | **15.0%** | `-301 ± 68` → **~1,660–1,680 CCRL** | **0** |
| **Stockfish `UCI_LimitStrength`** (`1700 / 1900 / 2100` @ 450 ms) | 96 | `28W - 12D - 56L` | **35.4%** | **1,774 ± 79 Elo** | **0** |
| — *vs Stockfish 1700* | 32 | `14W - 6D - 12L` | **53.1%** | ~1,722 | **0** |
| — *vs Stockfish 1900* | 32 | `9W - 4D - 19L` | **34.4%** | ~1,788 | **0** |
| — *vs Stockfish 2100* | 32 | `5W - 2D - 25L` | **18.8%** | ~1,856 | **0** |

### 3. Live Showmatch: 1,023-Byte C Engine vs Browser LLM Agent

Before publishing, we ran a live, unassisted showmatch on a local FIDE-refereed board (`tools/showmatch_server.py`) with a **Browser LLM Agent (White)** vs **Apex1K-Raw v35 (Black, 1,023 bytes)**.

- **Result at move 60 cap:** **Black +12 material** (`♖ + ♗ + ♘ + 2♙` vs bare King + `g3` pawn), forced mate in a few moves.
- **Average Apex1K-Raw think time:** **220 ms/move** (`0–16 ms` in the endgame).
- **Tactical highlight (`52...Rd2+ 53.Ke1 Nd4! 54.Kf1 Rf2+ 55.Ke1 Nf3+ 56.Kd1 Rd2+ 57.Kc1 Rxd5+!! 58.Kc2 Rxd7`):** `Apex1K-Raw` wove a mating net and executed a discovered check (`57...Rxd5+` from `Be3`) winning White's rook in **0 ms**.

![Showmatch Final Position](assets/showmatch_llm.png)

Full 60-move UCI game log: [`assets/showmatch_llm.txt`](assets/showmatch_llm.txt).

---

## Inside the 1,023 Bytes

- **Board & Move Generation:** `0x88` board (`char b[128]`), 17-byte ASCII delta vector `"RQS132ACR!#04PTac"[i-48]-66`, opponent castling & en passant decoding, automatic Queen promotion.
- **Search (Depth 11):**
  - Negamax Alpha-Beta with instant beta-cutoff loop termination `F(q,0,(a<B)<<7)`
  - Check-safe **Null Move Pruning** (`d-4`)
  - **Reverse Futility Pruning** (`d<4 & e-d*22>=B`)
  - **Futility Pruning** (`e+d*22>a`)
  - **Late Move Reduction** (`d-1-z/2`) on quiet moves
  - **7-ply Quiescence Search** (`d>-7`)
  - **3-Pass MVV Move Ordering** (high captures → low captures/promotions → quiet moves)
- **Evaluation:**
  - **1-unit resolution PeSTO material** encoded in an 8-byte ASCII string (`" ))@ BR~"[v%8]-32` → `P=9, N=32, B=34, R=50, Q=94`)
  - **Exact Rank Capture-PST Fix** (`+(v?x^(S-8)*14:0)` — eliminated phantom PST leaks on captures for **+120 Elo**!)
  - **Symmetric 2D Piece-Square Table:** pure symmetric rank advance `(x-q+8>>4)*(S*4-48)` + center-file parabola `(x%8-q%8)*(7-x%8-q%8)*5` (with King corner safety `-1` and neutral Queen `0`)

---

## Quick Start

### Compile & Play in Terminal

```bash
# GCC / Clang
gcc -O3 apex1k.c -o apex1k

# MSVC (0 warnings at /W2)
cl /O2 /Oi /Ot /GL /GS- /W2 apex1k.c /Fe:apex1k.exe /link /LTCG
```

**Console protocol (4-char UCI, Micro-Max / Toledo style):**
- Type a move + Enter (e.g. `e2e4`) to play for the side to move.
- Press Enter on an empty line (`\n`) to make **Apex1K-Raw** think and reply!

```text
e2e4
<Enter>
b8c6
d2d4
<Enter>
d7d5
```

### Play in Browser (Local Web Arena)

If you have `stockfish` installed (used purely as a FIDE legal-move referee):

```bash
python tools/showmatch_server.py --engine ./apex1k --stockfish stockfish --port 8765
```

Then open `http://127.0.0.1:8765` in your browser.

---

## License

MIT — see [LICENSE](LICENSE).
