<p align="center">
  <img src="assets/hero_banner.png" alt="Apex1K — 1,023 Raw Bytes C Chess Engine (~1,680 CCRL)" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Size-1%2C023_raw_bytes_(970_B_golf)-0ea5e9?style=for-the-badge" alt="1,023 raw bytes">
  <img src="https://img.shields.io/badge/Strength-~1%2C660--1%2C680_CCRL-22c55e?style=for-the-badge" alt="1660-1680 CCRL">
  <img src="https://img.shields.io/badge/vs_Frontier_LLMs-46.5_--_3.5_(93%25)-f59e0b?style=for-the-badge" alt="46.5 - 3.5 vs LLMs">
  <img src="https://img.shields.io/badge/Illegal_Moves-0_/_396_games-8b5cf6?style=for-the-badge" alt="0 illegal moves">
  <img src="https://img.shields.io/badge/License-MIT-64748b?style=for-the-badge" alt="MIT License">
</p>

<p align="center">
  <b>🇬🇧 English</b> &nbsp;|&nbsp; <a href="README.ru.md"><b>🇷🇺 Русский</b></a>
</p>

---

**Apex1K** is a standalone, zero-dependency C chess engine that fits inside **1,023 raw uncompressed bytes** (**1,009 non-whitespace characters** — 248 characters smaller than *Toledo Nanochess*), yet plays at **~1,660–1,680 CCRL** (**1,774 ± 79 Elo** against Stockfish `UCI_LimitStrength`, with verified wins against **Stockfish 2100**, decisive head-to-head victories over **Toledo Picochess**, **Toledo Nanochess**, and **Micro-Max 1.6**, and **0 illegal moves** across 396 FIDE-refereed games).

> Also included in [`variants/`](variants/):
> - [`apex1k_1007b.c`](variants/apex1k_1007b.c) — bit-identical **1,007 raw bytes** (`994` non-ws), standard C with `#include<stdio.h>`, 0 warnings.
> - [`apex1k_970b.c`](variants/apex1k_970b.c) — bit-identical **970 raw bytes** (`955` non-ws), extreme `getchar()` golf (**302 bytes smaller than Toledo Nanochess**).
> - [`apex1k_annotated.c`](variants/apex1k_annotated.c) — human-readable, line-by-line commented edition.

---

## The Entire Engine (1,023 Raw Bytes)

```c
#include<stdio.h>
#define F(i,a,b) for(int i=a;i<(b);i++)
char b[128],l[9],f,X,r,S=8;D(a,B,e,d,S){int u,t,h,x,v,p,s;a=d<1?e>a?e:a:d<4&e-d*22>=B||d>2&e>=B&&-D(-B,1-B,-e,d-4,S^24)>=B?B:a;F(z,0,(d>-7)*2+(e+d*22>a))F(q,0,(a<B)<<7)if(u=b[q],t=u&7,u&S)F(i," 3090150"[t]," 63A8598"[t])for(h="RQS132ACR!#04PTac"[i-48]-66,x=q;!((x+=h)&136);){if((v=b[x])&S||t<3&~h+!v)break;if(v%8==4)return 800+d;p=t<3&x%56<8;if(z==(v?v%8<3:2-p))b[q]=0,b[x]=u|p*7,s=-D(-B,-a,-(e+" ))@ BR~"[v%8]-32+p*85+((v?x^(S-8)*14:0)+(t-4?t<7:-1)*((x-q+8>>4)*(S*4-48)+(x%8-q%8)*(7-x%8-q%8)*5))/12),d-1-z/2,S^24),b[q]=u,b[x]=v,s>a&&(a=s,d>10)&&(f=q,X=x,r=p);if(v||t<5&&(t>2|h&1|q/32%3|x-q-h))break;}return a;}main(u){F(i,0,8)b[i]=8+(b[i+112]="63574536"[i]-40),b[i+16]=18,b[i+96]=9;for(;fgets(l,9,stdin);fflush(0)){if(*l>96)f=*l-l[1]*16+799,X=l[2]-l[3]*16+799,r=l[4]>96;else D(-999,999,0,11,S),printf("%c%d%c%d%s\n",97+f%8,8-f/16,97+X%8,8-X/16,"q"+!r);u=b[f];if(u%8<3&X-f&!b[X])b[X^16]=0;if(u%8==4&!(X+f&17))b[f+X>>1]=S|6,b[X*7-f*3>>2]=0;b[X]=u|r*7;b[f]=0;S^=24;}}
```

---

## Verified Benchmarks & The 1 KB Pareto Frontier

All matches were adjudicated by **Stockfish FIDE Referee** (100% legal move validation, checkmate, stalemate, 3-fold repetition, 50-move rule, insufficient material) across color-paired opening books.

<p align="center">
  <img src="assets/pareto_chart.png" alt="Tiny Chess Engine Pareto Frontier: Strength vs. Code Size" width="100%">
</p>

### 1. Weight-Class Comparison (1 KB & 2 KB Legends)

| Engine | Size (non-ws / raw) | Estimated CCRL | Notes |
|---|---:|---:|---|
| 1K ZX Chess (1982) | 672 B (Z80) | ~850–900 | Historical 1 KB pioneer |
| Kilobyte's Gambit | ~1,024 B | ~1,100 | Classic 1 KB engine |
| Toledo Nanochess | 1,257 B non-ws | ~1,150–1,250 | Famous C chess golf benchmark |
| **Apex1K** | **1,009 non-ws / 1,023 raw** | **~1,660–1,680** | **15.0% (90g) vs 2 KB Micro-Max 4.8** |
| *Apex1K (golf)* | *955 non-ws / 970 raw* | *~1,660–1,680* | *Bit-identical to `Apex1K` (`variants/apex1k_970b.c`)* |
| *Apex1K + Hash-Move TT (exp.)* | *1,248 non-ws / 1,262 raw* | *~1,790* | *25.0% (30g) vs Micro-Max 4.8* |
| *Apex1K + Full TT (exp.)* | *1,488 non-ws / 1,503 raw* | *~1,833* | *30.0% (30g) vs Micro-Max 4.8* |
| Micro-Max 4.8 (2 KB class) | 1,961 non-ws | ~1,940–2,002 | 2 KB legend with full TT + ID |

### 2. Direct Head-to-Head Results (`ill = 0` Across All 396 Official Games)

<p align="center">
  <img src="assets/rivals_chart.png" alt="Apex1K (1,023 B) vs Classic Tiny Chess Engines" width="100%">
</p>

| Opponent | Size / Language | Games | Score (`W-D-L`) | Win % | Δ Elo (95% Trinomial CI) | Avg ms/mv (`Apex1K` / Opp.) | Illegal |
|---|---|---:|---:|---:|---:|---:|---:|
| **Toledo Picochess** *(2007)* | `1,009 B` (`944` non-ws, C) | 40 | `33W - 7D - 0L` | **91.2%** | **+407 ± 153** | 568 / 98 ms | `0 / 2` |
| **Toledo Nanochess** *(2009)* | `1,326 B` (`1,257` non-ws, C) | 40 | `15W - 22D - 3L` | **65.0%** | **+108 ± 72** | 818 / 844 ms | `0 / 0` |
| **Micro-Max 1.6** *(H.G. Muller)* | `~1,433` non-ws (C, no TT) | 40 | `16W - 21D - 3L` | **66.2%** | **+117 ± 75** | 753 / 424 ms | `0 / 0` |
| **Sunfish 2026** *(Thomas Ahle)* | `~22 KB` (Python, 6×64 PST + TT) | 40 | `8W - 22D - 10L` | **47.5%** | **−17 ± 73** *(even)* | 673 / 616 ms | `0 / 0` |
| **Micro-Max 4.8** *(H.G. Muller)* | `~2,000 B` (C, full TT + ID) | 90 | `0W - 27D - 63L` | **15.0%** | **−301 ± 68** *(→ ~1,660 CCRL)* | ~500 / 360 cs | `0 / 0` |
| **Stockfish `UCI_LimitStrength`** | `1700 / 1900 / 2100` @ 450 ms | 96 | `28W - 12D - 56L` | **35.4%** | **1,774 ± 79 Elo** | ~450 ms | `0 / 0` |
| — *vs Stockfish 1700 / 1900 / 2100* | 32 games per level | 96 | `53.1%` / `34.4%` / `18.8%` | — | **5W-2D-25L vs SF 2100** | ~450 ms | `0 / 0` |

Full verified JSON logs for the 160 head-to-head rival engine games: [`assets/benchmarks_rivals.json`](assets/benchmarks_rivals.json).

---

## How Does 1,023 Bytes Play ~1,680 CCRL Chess?

Most sub-1 KB chess engines only fit a barebones 3–5 ply minimax search with material-only evaluation. **Apex1K** packs a modern selective search tree and calibrated positional evaluation into three lines of C through three key engineering breakthroughs (lifting it from our early 1 KB prototype at ~1,425 CCRL to **~1,680 CCRL** — **+260 Elo inside the exact same 1 KB budget**):

### 1. Modern Selective Search at Depth 11
- **0x88 Board & 17-Byte Direction Vector:** `char b[128]` with off-board check `(x+=h)&136` and a single shared 17-byte ASCII ray-delta table `"RQS132ACR!#04PTac"[i-48]-66`.
- **Instant Beta-Cutoff Loop Termination:** `F(q,0,(a<B)<<7)` evaluates to `128` while `a < B`, and immediately collapses to `0` on a beta cutoff — saving an explicit `break` statement.
- **Check-Safe Null Move Pruning (`R=3`):** `d>2&e>=B&&-D(-B,1-B,-e,d-4,S^24)>=B` safely prunes losing branches (because a king capture returns `800+d`, null move automatically fails low when in check!).
- **Reverse Futility Pruning (`RFP`) + Futility Pruning (`FP`):** `d<4&e-d*22>=B` and `e+d*22>a` trim hopeless quiet subtrees near the leaves.
- **3-Pass MVV Move Ordering + Quiet LMR (`d-1-z/2`):** Pass `z=0` searches high-value captures, `z=1` searches pawn captures & promotions, and `z=2` searches quiet moves with a 1-ply Late Move Reduction.
- **7-Ply Quiescence Search (`d>-7`):** Resolves tactical capture chains without horizon blunders or QSearch tree explosions.

### 2. Three Evaluation Breakthroughs Inside 1 KB
1. **Exact Rank Capture-PST Fix (`+120 Elo`):** Incremental PSTs suffer from *phantom PST* when an enemy piece is captured without removing its positional score. Adding `+(v?x^(S-8)*14:0)` cleanly strips the captured piece's rank bonus in just 18 bytes.
2. **Pure Symmetric Rank Delta (`(x-q+8>>4)*(S*4-48)`):** Naive `0x88` subtraction `x - q` leaks a `-7..+7` horizontal bias toward the a/h-files. Using `(x-q+8>>4)` yields an exact, symmetric rank delta across all 4,096 square pairs `(q, x)`.
3. **1-Unit Resolution PeSTO Material in 8 ASCII Bytes:** `" ))@ BR~"[v%8]-32` encodes `{0, 9, 9, 32, 0, 34, 50, 94}` (P=9, N=32, B=34, R=50, Q=94, promotion `+85`), paired with a center-file parabola `(x%8-q%8)*(7-x%8-q%8)*5`, King corner safety (`-1`), and neutral Queen (`0`).

### 3. Favorite Verified Bit-Golf Identities

| Expression | Equivalent Logic | Domain Verified |
|---|---|---|
| `x%56<8` | Pawn promotion rank (rank 1 or 8) | All 64 valid `0x88` squares |
| `q/32%3` | Pawn NOT on starting rank (2 or 7) | All pawn ranks 2..7 |
| `x/16+t*3-8` | Pawn double-push eligibility (in `970 B` golf) | Both white (`t=1`) & black (`t=2`) |
| `!(u&3\|X+f&17)` | Castling move detector (`King` + 2-sq horizontal) | All 420+ legal king moves |
| `X*7-f*3>>2` | Castling rook's original corner square | All 4 castling moves |
| `x-q+8>>4` | Exact signed rank delta `x/16 - q/16` | All 4,096 pairs `(x, q)` |

### 4. Why 1,024 Bytes Is a Physical Pareto Cliff
Can a **Transposition Table + Iterative Deepening (TT + ID)** fit under 1,024 raw bytes? We tested it rigorously:
- **Above 1 KB:** Adding Zobrist Hash-Move TT + ID (`Hash-Move TT + ID`, `1,262 B`) jumps to **25.0%** vs Micro-Max 4.8 (**~1,790 CCRL**), and Full TT + ID (`Full TT + ID`, `1,503 B`) hits **30.0%** (**~1,833 CCRL**).
- **Inside 1 KB:** Even after compressing `Apex1K` losslessly down to **970 raw bytes**, fitting TT + ID still needs `~1,073–1,187 B`. Cutting `Apex1K`'s Capture-PST and 2D PST to make room drops strength by **-150 to -250 Elo** (`0W-0D-10L` vs Micro-Max 4.8). Thus `Apex1K` sits right on the **empirical 1 KB Pareto frontier**.

---

## Official 50-Game Multi-Lab Match: 1,023 Bytes C vs Frontier LLMs (`46.5 – 3.5`)

To see how a 1 KB C engine compares against modern frontier LLMs across **4 major AI labs** (Google, DeepSeek, Anthropic, OpenAI), we ran an official **50-game color-paired match** (5 balanced openings × 2 colors = 10 games per model, up to 3 honest retries on illegal moves, adjudicated by **Stockfish FIDE Referee**):

<p align="center">
  <img src="assets/showmatch_llm_arena.png" alt="Official 50-Game Match: Apex1K (1,023 B) 46.5 - 3.5 Frontier LLMs" width="100%">
</p>

| Opponent (Lab) | Mode | Games | Score (`Apex1K – LLM`) | Outcomes (Apex Mates / Draws / LLM Mates / Forfeits) | Avg LLM Time | LLM Tokens |
|---|---|---:|---:|---:|---:|---:|
| **`gemini-4-hydrogen`** (Google) | Native Deep Reasoning | 10 | **`6.5 – 3.5`** | **5** / **3** / 2 / **0** *(27-move mate `27. Rf8#` in G9)* | 24.9 s | **1,440,089** |
| **`deepseek-flash`** (DeepSeek) | Non-think (`disabled`) | 10 | **`10.0 – 0.0`** | **7** / 0 / 0 / 3 *(fastest: 11 moves, `11. Qxd8#`)* | ~1.5 s | — |
| **`deepseek-v4-pro`** (DeepSeek) | Non-think (`disabled`) | 10 | **`10.0 – 0.0`** | 0 / 0 / 0 / 10 *(forfeits under tactical pressure)* | ~1.8 s | — |
| **`claude-sonnet-5-6`** (Anthropic) | Reasoning (`4,096 tok/mv`) | 10 | **`10.0 – 0.0`** | 0 / 0 / 0 / 10 *(overthink / illegal under tactics)* | 22.8 s | 237,969 |
| **`gpt-6.3-astra`** (OpenAI) | Reasoning (`4,096 tok/mv`) | 10 | **`10.0 – 0.0`** | 0 / 0 / 0 / 10 *(overthink / illegal under tactics)* | 23.5 s | 162,941 |
| **Total (4 AI Labs)** | **Stockfish FIDE Referee** | **50** | **`46.5 – 3.5` (93.0%)** | **12 checkmates / 3 draws / 2 losses / 33 forfeits** | — | **>1.84M+ tok** |

Full verified move logs & FENs for all 50 games: [`assets/showmatch_all_llms.json`](assets/showmatch_all_llms.json).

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
- Enter a move (`e2e4` + Enter) to play for the side to move.
- Press Enter on an empty line (`\n`) to let **Apex1K** think and reply!

```text
e2e4
<Enter>
b8c6
d2d4
<Enter>
d7d5
```

### Play in Browser (Local Web Arena)

With any `stockfish` binary installed (used strictly as a FIDE legal-move referee):

```bash
python tools/showmatch_server.py --engine ./apex1k --stockfish stockfish --port 8765
```

Then open `http://127.0.0.1:8765` in your browser.

---

## License

MIT — see [LICENSE](LICENSE).
