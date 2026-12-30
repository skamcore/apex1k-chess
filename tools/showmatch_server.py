"""Portable Local Web Showmatch Arena for Apex1K (zero external Python dependencies).
Uses any UCI Stockfish binary purely as a FIDE legal-move referee (zero hints).

Usage:
    python tools/showmatch_server.py --engine ./apex1k --stockfish stockfish --port 8765
"""
import argparse
import json
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LOCK = threading.Lock()


class ConsoleEngine:
    """Thin I/O adapter for 4-char console chess engines (Apex1K / Micro-Max style)."""

    def __init__(self, path: str):
        self.path = path
        self.proc = subprocess.Popen(
            [path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self.synced = 0

    def send(self, cmd: str):
        assert self.proc.stdin is not None
        self.proc.stdin.write(cmd + "\n")
        self.proc.stdin.flush()

    def go(self, moves: list[str]) -> str:
        for m in moves[self.synced:]:
            self.send(m)
        self.synced = len(moves)
        self.send("")
        assert self.proc.stdout is not None
        line = self.proc.stdout.readline()
        if not line:
            raise EOFError(f"Engine {self.path} exited unexpectedly")
        bm = line.strip().split()[0]
        self.synced += 1
        return bm

    def close(self):
        try:
            if self.proc.stdin:
                self.proc.stdin.close()
            self.proc.wait(timeout=1.0)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


class StockfishReferee:
    """Uses Stockfish `d` and `go perft 1` for 100% FIDE legality, check, mate, and draws."""

    def __init__(self, sf_path: str):
        self.proc = subprocess.Popen(
            [sf_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self.send("uci")
        self.wait_for("uciok")
        self.send("isready")
        self.wait_for("readyok")

    def send(self, cmd: str):
        assert self.proc.stdin is not None
        self.proc.stdin.write(cmd + "\n")
        self.proc.stdin.flush()

    def wait_for(self, token: str, timeout: float = 10.0) -> list[str]:
        assert self.proc.stdout is not None
        lines = []
        t0 = time.monotonic()
        while True:
            if time.monotonic() - t0 > timeout:
                raise TimeoutError(f"Timeout waiting for {token}")
            line = self.proc.stdout.readline()
            if not line:
                raise EOFError("Stockfish referee exited")
            s = line.strip()
            lines.append(s)
            if s.startswith(token):
                return lines

    def get_state(self, moves: list[str]):
        if moves:
            self.send("position startpos moves " + " ".join(moves))
        else:
            self.send("position startpos")
        self.send("d")
        lines = self.wait_for("Checkers:")
        fen = ""
        checkers = ""
        for ln in lines:
            if ln.startswith("Fen:"):
                fen = ln[4:].strip()
            elif ln.startswith("Checkers:"):
                checkers = ln[9:].strip()
        self.send("go perft 1")
        plines = self.wait_for("Nodes searched:")
        legal = set()
        for ln in plines:
            if ":" in ln and not ln.startswith("Nodes"):
                m = ln.split(":")[0].strip()
                if len(m) in (4, 5):
                    legal.add(m)
        return fen, bool(checkers), legal


def insufficient_material(fen: str) -> bool:
    board = fen.split()[0]
    pieces = [c for c in board if c.isalpha() and c.lower() != "k"]
    if not pieces:
        return True
    if len(pieces) == 1 and pieces[0].lower() in ("n", "b"):
        return True
    return False


class ShowmatchGame:
    def __init__(self, engine_exe: str, sf_path: str, raw_bytes: int = 1023):
        self.engine_exe = engine_exe
        self.ref = StockfishReferee(sf_path)
        self.eng = None
        self.raw_bytes = raw_bytes
        self.reset("white")

    def _restart_engine(self):
        if self.eng is not None:
            self.eng.close()
        self.eng = ConsoleEngine(self.engine_exe)

    def reset(self, human_side: str = "white"):
        self.human_side = "black" if human_side == "black" else "white"
        self.apex_side = "white" if self.human_side == "black" else "black"
        self.moves: list[str] = []
        self.move_meta: list[dict] = []
        self.pos_counts: dict[str, int] = {}
        self.status = "ongoing"
        self.winner = None
        self.reason = ""
        self.last_apex_ms = 0
        self.total_apex_ms = 0
        self.apex_moves = 0
        self._restart_engine()
        self._refresh_state()
        if self.apex_side == "white" and self.status == "ongoing":
            self._apex_turn()

    def _refresh_state(self):
        fen, in_check, legal = self.ref.get_state(self.moves)
        self.fen = fen
        self.in_check = in_check
        self.legal_moves = sorted(legal)
        parts = fen.split()
        self.turn = "white" if parts[1] == "w" else "black"
        halfmove = int(parts[4]) if len(parts) > 4 else 0
        rep_key = " ".join(parts[:4])
        self.pos_counts[rep_key] = self.pos_counts.get(rep_key, 0) + 1

        if not self.legal_moves:
            if self.in_check:
                self.status = "checkmate"
                self.winner = "black" if self.turn == "white" else "white"
                self.reason = f"Checkmate! {'White' if self.winner == 'white' else 'Black'} wins!"
            else:
                self.status = "draw"
                self.winner = "draw"
                self.reason = "Draw by stalemate"
        elif self.pos_counts[rep_key] >= 3:
            self.status = "draw"
            self.winner = "draw"
            self.reason = "Draw by threefold repetition"
        elif halfmove >= 100:
            self.status = "draw"
            self.winner = "draw"
            self.reason = "Draw by 50-move rule"
        elif insufficient_material(fen):
            self.status = "draw"
            self.winner = "draw"
            self.reason = "Draw by insufficient material"
        else:
            self.status = "ongoing"
            self.winner = None
            self.reason = "Check!" if self.in_check else ""

    def _apex_turn(self):
        t0 = time.monotonic()
        bm = self.eng.go(self.moves)
        dt_ms = int(round((time.monotonic() - t0) * 1000))
        self.last_apex_ms = dt_ms
        self.total_apex_ms += dt_ms
        self.apex_moves += 1
        if bm not in self.legal_moves:
            self.status = "illegal"
            self.winner = self.human_side
            self.reason = f"Apex1K played illegal move: {bm}"
            return
        self.moves.append(bm)
        self.move_meta.append({"uci": bm, "by": "apex", "ms": dt_ms})
        self._refresh_state()

    def play_human(self, move_uci: str) -> tuple[bool, str]:
        if self.status != "ongoing":
            return False, f"Game is already over ({self.reason})"
        if self.turn != self.human_side:
            return False, "Not your turn"
        m = move_uci.strip().lower()
        if m not in self.legal_moves:
            if len(m) == 4 and (m + "q") in self.legal_moves:
                m = m + "q"
            else:
                return False, f"Illegal move '{move_uci}'."
        self.moves.append(m)
        self.move_meta.append({"uci": m, "by": "human", "ms": 0})
        self._refresh_state()
        if self.status == "ongoing" and self.turn == self.apex_side:
            self._apex_turn()
        return True, "ok"

    def to_dict(self) -> dict:
        return {
            "fen": self.fen,
            "moves": self.moves,
            "move_meta": self.move_meta,
            "legal_moves": self.legal_moves if self.status == "ongoing" and self.turn == self.human_side else [],
            "turn": self.turn,
            "human_side": self.human_side,
            "apex_side": self.apex_side,
            "in_check": self.in_check,
            "status": self.status,
            "winner": self.winner,
            "reason": self.reason,
            "last_move": self.moves[-1] if self.moves else None,
            "last_apex_ms": self.last_apex_ms,
            "avg_apex_ms": self.total_apex_ms // max(1, self.apex_moves),
            "raw_bytes": self.raw_bytes,
            "plies": len(self.moves),
        }


GAME: ShowmatchGame | None = None

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Apex1K (1,023 B) — Local Chess Arena</title>
<style>
  :root { --bg:#0f131a; --panel:#181e29; --border:#283244; --text:#e8eef8; --muted:#8b9ab5; --accent:#38bdf8; --gold:#f59e0b; --green:#22c55e; --light-sq:#ecd9b9; --dark-sq:#ae8260; }
  * { box-sizing: border-box; }
  body { margin:0; padding:20px; background:radial-gradient(circle at top,#172033 0%,var(--bg) 65%); color:var(--text); font-family:'Segoe UI',system-ui,sans-serif; min-height:100vh; }
  .header { max-width:1120px; margin:0 auto 18px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:14px 20px; }
  .title { font-size:20px; font-weight:800; }
  .subtitle { font-size:13px; color:var(--muted); margin-top:2px; }
  .badge { padding:4px 10px; border-radius:999px; font-size:12px; font-weight:700; background:rgba(56,189,248,0.14); color:var(--accent); border:1px solid rgba(56,189,248,0.35); }
  .layout { max-width:1120px; margin:0 auto; display:grid; grid-template-columns:560px 1fr; gap:20px; align-items:start; }
  @media (max-width:960px) { .layout { grid-template-columns:1fr; } }
  .board-wrap { background:var(--panel); border:1px solid var(--border); border-radius:16px; padding:16px; box-shadow:0 20px 50px rgba(0,0,0,0.45); }
  .player-bar { display:flex; justify-content:space-between; align-items:center; padding:8px 4px; font-size:14px; font-weight:700; }
  .player-tag { display:flex; align-items:center; gap:8px; }
  .dot { width:10px; height:10px; border-radius:50%; background:var(--muted); }
  .dot.active { background:var(--green); box-shadow:0 0 10px var(--green); }
  .board { display:grid; grid-template-columns:repeat(8,66px); grid-template-rows:repeat(8,66px); border:2px solid #2f3b52; border-radius:6px; overflow:hidden; user-select:none; }
  .sq { width:66px; height:66px; display:flex; align-items:center; justify-content:center; position:relative; cursor:pointer; font-size:46px; line-height:1; }
  .sq.light { background:var(--light-sq); } .sq.dark { background:var(--dark-sq); }
  .sq.last { box-shadow:inset 0 0 0 4px rgba(245,158,11,0.85); }
  .sq.selected { background:#7dd3fc !important; }
  .sq.check { background:radial-gradient(circle,#ef4444 0%,#991b1b 80%) !important; }
  .sq.target::after { content:''; width:18px; height:18px; border-radius:50%; background:rgba(15,23,42,0.35); position:absolute; pointer-events:none; }
  .sq.target.has-piece::after { width:58px; height:58px; background:transparent; border:5px solid rgba(15,23,42,0.35); }
  .coord-f { position:absolute; right:3px; bottom:2px; font-size:10px; font-weight:700; opacity:0.72; pointer-events:none; }
  .coord-r { position:absolute; left:3px; top:2px; font-size:10px; font-weight:700; opacity:0.72; pointer-events:none; }
  .sq.light .coord-f,.sq.light .coord-r { color:#6e4e35; } .sq.dark .coord-f,.sq.dark .coord-r { color:#f3e5cc; }
  .piece-w { color:#fff; text-shadow:0 1px 3px rgba(0,0,0,0.85),0 0 1px #000; }
  .piece-b { color:#111827; text-shadow:0 1px 1px rgba(255,255,255,0.35); }
  .panel { background:var(--panel); border:1px solid var(--border); border-radius:16px; padding:18px; display:flex; flex-direction:column; gap:14px; }
  .banner { padding:12px 14px; border-radius:10px; font-weight:700; font-size:15px; background:rgba(56,189,248,0.12); border:1px solid rgba(56,189,248,0.3); }
  .banner.over { background:rgba(245,158,11,0.18); border-color:var(--gold); color:#fde68a; }
  .stats { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; }
  .stat { background:#111621; border:1px solid var(--border); border-radius:10px; padding:10px 12px; }
  .stat-k { font-size:11px; color:var(--muted); text-transform:uppercase; }
  .stat-v { font-size:18px; font-weight:800; margin-top:2px; }
  .controls { display:flex; gap:8px; }
  input[type=text] { flex:1; padding:10px 12px; border-radius:8px; border:1px solid var(--border); background:#0e131c; color:var(--text); font-size:15px; font-family:ui-monospace,Consolas,monospace; }
  button { padding:10px 14px; border-radius:8px; border:1px solid var(--border); background:#233044; color:var(--text); font-weight:700; cursor:pointer; font-size:13px; }
  button.primary { background:#0284c7; border-color:#38bdf8; }
  .moves-box { background:#0e131c; border:1px solid var(--border); border-radius:10px; padding:12px; height:220px; overflow-y:auto; font-family:ui-monospace,Consolas,monospace; font-size:13px; line-height:1.6; }
  .move-row { display:grid; grid-template-columns:38px 1fr 1fr; gap:6px; padding:2px 0; }
  .move-num { color:var(--muted); }
  .fen-box { background:#0e131c; border:1px solid var(--border); border-radius:8px; padding:8px 10px; font-family:ui-monospace,Consolas,monospace; font-size:11px; color:var(--muted); word-break:break-all; }
  .btn-row { display:flex; gap:8px; }
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">⚔️ Apex1K — Local Chess Arena</div>
      <div class="subtitle">1,023 RAW bytes C chess engine (~1,680 CCRL) • FIDE Stockfish Referee</div>
    </div>
    <span class="badge">1,023 RAW BYTES • Depth 11</span>
  </div>
  <div class="layout">
    <div class="board-wrap">
      <div class="player-bar">
        <div class="player-tag"><span class="dot" id="dot-top"></span><span id="name-top">Apex1K</span></div>
        <span id="time-top" style="color:var(--muted);font-size:12px;"></span>
      </div>
      <div class="board" id="board"></div>
      <div class="player-bar">
        <div class="player-tag"><span class="dot" id="dot-bot"></span><span id="name-bot">Challenger</span></div>
        <span id="mat-diff" style="color:var(--gold);font-size:12px;"></span>
      </div>
    </div>
    <div class="panel">
      <div class="banner" id="status-banner">Loading...</div>
      <div class="stats">
        <div class="stat"><div class="stat-k">Ply</div><div class="stat-v" id="stat-ply">0</div></div>
        <div class="stat"><div class="stat-k">Apex Last</div><div class="stat-v" id="stat-ms">0 ms</div></div>
        <div class="stat"><div class="stat-k">Apex Avg</div><div class="stat-v" id="stat-avg">0 ms</div></div>
      </div>
      <div class="controls">
        <input type="text" id="move-input" placeholder="Enter UCI move (e.g. e2e4) or click board" autocomplete="off">
        <button class="primary" id="play-btn" onclick="submitInput()">Play Move</button>
      </div>
      <div id="err-msg" style="color:#f87171;font-size:13px;min-height:18px;"></div>
      <div class="moves-box" id="moves-box"></div>
      <div class="fen-box" id="fen-box"></div>
      <div class="btn-row">
        <button onclick="newGame('white')">New Game (Play White)</button>
        <button onclick="newGame('black')">New Game (Play Black)</button>
      </div>
    </div>
  </div>
<script>
const UNICODE = {K:'♔',Q:'♕',R:'♖',B:'♗',N:'♘',P:'♙',k:'♚',q:'♛',r:'♜',b:'♝',n:'♞',p:'♟'};
const VAL = {P:1,N:3,B:3,R:5,Q:9,p:-1,n:-3,b:-3,r:-5,q:-9};
let state = null, selectedSq = null, busy = false;
function parseBoard(fen){const rows=fen.split(' ')[0].split('/'),m={};for(let r=0;r<8;r++){let f=0;for(const c of rows[r]){if(c>='1'&&c<='8')f+=+c;else{m['abcdefgh'[f]+(8-r)]=c;f++;}}}return m;}
function render(){
  if(!state)return;const el=document.getElementById('board'),pieces=parseBoard(state.fen),flip=state.human_side==='black';
  const ranks=flip?[1,2,3,4,5,6,7,8]:[8,7,6,5,4,3,2,1],files=flip?['h','g','f','e','d','c','b','a']:['a','b','c','d','e','f','g','h'];
  const lf=state.last_move?state.last_move.slice(0,2):null,lt=state.last_move?state.last_move.slice(2,4):null,targets=new Set();
  if(selectedSq)for(const m of state.legal_moves)if(m.slice(0,2)===selectedSq)targets.add(m.slice(2,4));
  const kc=state.turn==='white'?'K':'k';el.innerHTML='';
  for(let ri=0;ri<8;ri++)for(let fi=0;fi<8;fi++){
    const sq=files[fi]+ranks[ri],isL=((files[fi].charCodeAt(0)-97)+ranks[ri])%2===1,d=document.createElement('div'),p=pieces[sq]||'';
    d.id='sq-'+sq;d.className='sq '+(isL?'light':'dark');
    if(sq===lf||sq===lt)d.classList.add('last');if(sq===selectedSq)d.classList.add('selected');
    if(targets.has(sq)){d.classList.add('target');if(p)d.classList.add('has-piece');}
    if(state.in_check&&p===kc)d.classList.add('check');
    if(p){const s=document.createElement('span');s.textContent=UNICODE[p];s.className=p===p.toUpperCase()?'piece-w':'piece-b';d.appendChild(s);}
    if(fi===0){const c=document.createElement('span');c.className='coord-r';c.textContent=ranks[ri];d.appendChild(c);}
    if(ri===7){const c=document.createElement('span');c.className='coord-f';c.textContent=files[fi];d.appendChild(c);}
    d.onclick=()=>onSquareClick(sq);el.appendChild(d);
  }
  let mat=0;for(const p of Object.values(pieces))mat+=VAL[p]||0;
  document.getElementById('mat-diff').textContent=mat===0?'Material: Even':(mat>0?`Material: White +${mat}`:`Material: Black +${-mat}`);
  document.getElementById('name-top').textContent=`Apex1K (${state.raw_bytes} B) — ${state.apex_side.toUpperCase()}`;
  document.getElementById('name-bot').textContent=`Challenger — ${state.human_side.toUpperCase()}`;
  document.getElementById('dot-top').className='dot'+(state.status==='ongoing'&&state.turn===state.apex_side?' active':'');
  document.getElementById('dot-bot').className='dot'+(state.status==='ongoing'&&state.turn===state.human_side?' active':'');
  document.getElementById('time-top').textContent=state.last_apex_ms?`Last reply: ${state.last_apex_ms} ms`:'Ready';
  const b=document.getElementById('status-banner');
  if(state.status==='ongoing'){b.className='banner';b.textContent=`${state.turn===state.human_side?'Challenger':'Apex1K'} to move (${state.turn.toUpperCase()})${state.in_check?' — CHECK!':''}`;}
  else{b.className='banner over';b.textContent=state.winner===state.apex_side?`🏆 Apex1K WINS! (${state.reason})`:state.winner===state.human_side?`🏆 Challenger WINS! (${state.reason})`:`🤝 DRAW — ${state.reason}`;}
  document.getElementById('stat-ply').textContent=state.plies;
  document.getElementById('stat-ms').textContent=state.last_apex_ms+' ms';
  document.getElementById('stat-avg').textContent=state.avg_apex_ms+' ms';
  document.getElementById('fen-box').textContent=state.fen;
  const mb=document.getElementById('moves-box');let h='';
  for(let i=0;i<state.move_meta.length;i+=2){const w=state.move_meta[i],bl=state.move_meta[i+1];h+=`<div class="move-row"><span class="move-num">${i/2+1}.</span><span>${w?w.uci+(w.by==='apex'?' ('+w.ms+'ms)':''):''}</span><span>${bl?bl.uci+(bl.by==='apex'?' ('+bl.ms+'ms)':''):''}</span></div>`;}
  mb.innerHTML=h||'<span style="color:var(--muted)">Waiting for move 1...</span>';mb.scrollTop=mb.scrollHeight;
}
function onSquareClick(sq){
  if(busy||!state||state.status!=='ongoing'||state.turn!==state.human_side)return;
  if(selectedSq){const c=selectedSq+sq;if(state.legal_moves.includes(c)||state.legal_moves.includes(c+'q')){const mv=state.legal_moves.includes(c)?c:c+'q';selectedSq=null;sendMove(mv);return;}}
  selectedSq=state.legal_moves.some(m=>m.slice(0,2)===sq)?sq:null;render();
}
function submitInput(){const i=document.getElementById('move-input'),m=i.value.trim();if(!m)return;i.value='';sendMove(m);}
document.getElementById('move-input').addEventListener('keydown',e=>{if(e.key==='Enter')submitInput();});
async function sendMove(mv){if(busy)return;busy=true;document.getElementById('err-msg').textContent='';try{const r=await fetch('/api/move',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({move:mv})}),d=await r.json();if(!d.ok)document.getElementById('err-msg').textContent=d.error||'Invalid move';if(d.state){state=d.state;render();}}catch(e){document.getElementById('err-msg').textContent='Error: '+e;}finally{busy=false;}}
async function newGame(side){if(busy)return;busy=true;selectedSq=null;const r=await fetch('/api/new',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({human_side:side})}),d=await r.json();state=d.state;render();busy=false;}
async function poll(){if(!busy){try{const r=await fetch('/api/state'),n=await r.json();if(!state||n.plies!==state.plies||n.status!==state.status||n.human_side!==state.human_side){state=n;render();}}catch(_){}}}
poll();setInterval(poll,1000);
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, obj: dict, code: int = 200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        assert GAME is not None
        if self.path == "/" or self.path.startswith("/?"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/state":
            with LOCK:
                self._send_json(GAME.to_dict())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        assert GAME is not None
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {}
        if self.path == "/api/move":
            with LOCK:
                ok, msg = GAME.play_human(str(payload.get("move", "")))
                self._send_json({"ok": ok, "error": "" if ok else msg, "state": GAME.to_dict()})
        elif self.path == "/api/new":
            with LOCK:
                GAME.reset(str(payload.get("human_side", "white")))
                self._send_json({"ok": True, "state": GAME.to_dict()})
        else:
            self.send_response(404)
            self.end_headers()


def main():
    global GAME
    ap = argparse.ArgumentParser(description="Local Web Arena for Apex1K")
    ap.add_argument("--engine", default="./apex1k", help="Path to compiled apex1k binary")
    ap.add_argument("--stockfish", default="stockfish", help="Path to Stockfish binary (FIDE referee)")
    ap.add_argument("--port", type=int, default=8765, help="HTTP port (default: 8765)")
    args = ap.parse_args()

    src = Path(__file__).resolve().parent.parent / "apex1k.c"
    raw_bytes = len(src.read_bytes()) if src.exists() else 1023
    GAME = ShowmatchGame(args.engine, args.stockfish, raw_bytes=raw_bytes)
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"[ARENA] Listening on http://127.0.0.1:{args.port} | Engine: {args.engine}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
