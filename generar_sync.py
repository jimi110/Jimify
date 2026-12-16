#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generar_sync.py  ·  crea  sync.json  y  sync.bin  para la web (todo en la raíz, sin carpetas)

Para CADA canción del index.html:
  1. Baja el audio del vídeo de YouTube (yt-dlp).
  2. Transcribe ese audio con Whisper (faster-whisper), palabra por palabra, con sus tiempos reales.
  3. Alinea la letra de LRCLIB con lo que Whisper OYE  ->  cada letra/palabra con su tiempo EXACTO en ESE vídeo
     (intros, diálogos, cortes y versiones distintas dejan de importar).
  4. Guarda además el espectro real del audio (para las ondas de los bordes) y los colores del vídeo
     (para el fondo ambient), así funcionan en móvil y en PC, sin permisos ni capturas.

Uso rápido (en tu PC, una sola vez; se puede parar y seguir otro día, lo ya hecho se salta):
    pip install -r requisitos_sync.txt          (y tener ffmpeg instalado)
    python generar_sync.py                      (todas las canciones)
    python generar_sync.py --only METRIKA       (solo un grupo, o "GRUPO|CANCIÓN")
    python generar_sync.py --model small        (más rápido, algo menos preciso; por defecto "medium")
Después sube  sync.json  y  sync.bin  a la raíz de GitHub junto a index.html.
"""
import argparse, difflib, json, math, os, re, shutil, struct, subprocess, sys, tempfile, time, unicodedata
import urllib.parse, urllib.request

UA = {"User-Agent": "JimiDance-sync/1.0 (+https://github.com)"}

# ───────────────────────── leer la base de datos del index.html ─────────────────────────
def _scan(text, pos, close):
    """Lee los elementos de S("a","b") o de [{n:"a",v:"id"},...] hasta el cierre. Devuelve (lista de (nombre,id), nueva_pos)."""
    items, i, n = [], pos, len(text)
    while i < n:
        c = text[i]
        if c == close:
            return items, i + 1
        if c == '"':
            j = i + 1
            while text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            items.append((json.loads(text[i:j + 1]), ""))
            i = j + 1
        elif c == "{":
            j = text.index("}", i)
            body = text[i:j + 1]
            nm = re.search(r'n:"((?:[^"\\]|\\.)*)"', body)
            v = re.search(r'v:"([\w-]*)"', body)
            items.append((json.loads('"' + nm.group(1) + '"'), v.group(1) if v else ""))
            i = j + 1
        else:
            i += 1
    raise ValueError("lista sin cerrar")

def parse_db(html_path):
    html = open(html_path, encoding="utf-8").read()
    a = html.index("const DB=[")
    b = html.index("\n];", a)
    db = html[a:b]
    out = []
    heads = list(re.finditer(r'\{n:"((?:[^"\\]|\\.)*)",h:\d+,al:\[', db))
    for k, m in enumerate(heads):
        g = json.loads('"' + m.group(1) + '"')
        seg = db[m.end(): heads[k + 1].start() if k + 1 < len(heads) else len(db)]
        for am in re.finditer(r'\{t:"((?:[^"\\]|\\.)*)",y:"(?:[^"\\]|\\.)*",s:(S\(|\[)', seg):
            alb = json.loads('"' + am.group(1) + '"')
            songs, _ = _scan(seg, am.end(), ")" if am.group(2) == "S(" else "]")
            for name, vid in songs:
                out.append({"g": g, "a": alb, "s": name, "v": vid})
    return out

# ───────────────────────── YouTube (yt-dlp) ─────────────────────────
def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def yt_search(group, song):
    q = f"ytsearch6:{group} {song.split(' (')[0]} official"
    r = run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "--dump-json", "--no-warnings", q])
    cand = []
    for ln in r.stdout.splitlines():
        try:
            j = json.loads(ln)
        except Exception:
            continue
        cand.append(j)
    bad = re.compile(r"(cover|reaction|lyrics?|tutorial|karaoke|slowed|sped|nightcore|8d|fancam|instrumental|teaser|behind|dance practice)", re.I)
    flat = lambda x: re.sub(r"\W+", "", x.lower())
    gn, sn = flat(group), flat(song.split(" (")[0])
    best, bs = None, -1
    for j in cand:
        t = flat(j.get("title") or "")
        d = j.get("duration") or 0
        sc = (2 if sn in t else 0) + (1 if gn in t or gn in flat(j.get("channel") or "") else 0) - (3 if bad.search(j.get("title") or "") else 0)
        if 60 <= d <= 600:
            sc += 1
        if sc > bs:
            best, bs = j, sc
    return best["id"] if best and bs >= 2 else ""

def dl_audio(vid, d, cookies=None):
    out = os.path.join(d, vid + ".%(ext)s")
    cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist", "-q", "--no-warnings", "-f", "ba[ext=m4a]/ba/b", "--print", "%(duration)s", "--no-simulate", "-o", out, "https://www.youtube.com/watch?v=" + vid]
    if cookies:
        cmd[3:3] = ["--cookies-from-browser", cookies]
    r = run(cmd)
    files = [f for f in os.listdir(d) if f.startswith(vid + ".") and not f.endswith((".part", ".ytdl"))]
    if r.returncode != 0 or not files:
        raise RuntimeError((r.stderr or "no se pudo bajar el audio").strip().splitlines()[-1] if (r.stderr or "").strip() else "no se pudo bajar el audio")
    try:
        dur = float(r.stdout.strip().splitlines()[-1])
    except Exception:
        dur = 0.0
    return os.path.join(d, files[0]), dur

def dl_video_small(vid, d, cookies=None):
    out = os.path.join(d, vid + ".v.%(ext)s")
    cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist", "-q", "--no-warnings", "-f", "worstvideo[ext=mp4]/worstvideo/worst", "-o", out, "https://www.youtube.com/watch?v=" + vid]
    if cookies:
        cmd[3:3] = ["--cookies-from-browser", cookies]
    run(cmd)
    files = [f for f in os.listdir(d) if f.startswith(vid + ".v.") and not f.endswith((".part", ".ytdl"))]
    return os.path.join(d, files[0]) if files else None

# ───────────────────────── letra (LRCLIB) ─────────────────────────
def http_json(url, timeout=15):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))

def lrc_parse(t):
    out = []
    for ln in str(t).split("\n"):
        ts = re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\]", ln)
        tx = re.sub(r"\[[^\]]*\]", "", ln).strip()
        if not tx:
            continue
        for m, s in ts:
            out.append((int(m) * 60 + float(s), tx))
    out.sort(key=lambda x: x[0])
    return out

def lrclib(group, song, dur):
    name = song.split(" (")[0].replace("[", "").replace("]", "")
    cands = []
    for q in ("track_name=%s&artist_name=%s" % (urllib.parse.quote(name), urllib.parse.quote(group)), "q=" + urllib.parse.quote(group + " " + name), "q=" + urllib.parse.quote(name)):
        try:
            r = http_json("https://lrclib.net/api/search?" + q)
            if isinstance(r, list):
                for x in r:
                    x["_q3"] = q == "q=" + urllib.parse.quote(name)
                cands += r
        except Exception:
            pass
    seen, c = set(), []
    for x in cands:
        if x.get("id") in seen or x.get("instrumental"):
            continue
        seen.add(x.get("id"))
        if x.get("syncedLyrics") or x.get("plainLyrics"):
            c.append(x)
    if not c:
        return None
    nz = lambda z: re.sub(r"[^a-z0-9가-힣ぁ-んァ-ン一-龥]", "", str(z or "").lower())
    ga = nz(group)
    f = [x for x in c if nz(x.get("artistName")) and (nz(x.get("artistName")) in ga or ga in nz(x.get("artistName")))]
    pool = f or [x for x in c if not x.get("_q3") or (dur and abs((x.get("duration") or 0) - dur) <= 4)]
    if not pool:
        return None
    df = lambda x: abs((x.get("duration") or 0) - dur) if dur else 0
    pool.sort(key=lambda x: (0 if x.get("syncedLyrics") else 1, df(x)))
    best = pool[0]
    if best.get("syncedLyrics"):
        lines = lrc_parse(best["syncedLyrics"])
        if len(lines) >= 4:
            return {"lines": lines, "synced": True, "dur": best.get("duration") or 0}
    pl = [ln.strip() for ln in str(best.get("plainLyrics") or "").split("\n") if ln.strip()]
    if len(pl) >= 4:
        return {"lines": [(None, x) for x in pl], "synced": False, "dur": best.get("duration") or 0}
    return None

# ───────────────────────── alineación letra ⇄ voz ─────────────────────────
def _fold(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return "".join(ch for ch in s if ch.isalnum())

_CJK = re.compile(r"[぀-ヿ㐀-鿿]")

def _tokens(text):
    """Palabras de una línea: con espacios (español, coreano…) o carácter a carácter si es japonés/chino sin espacios."""
    out = []
    for w in text.split(" "):
        if not w:
            continue
        if _CJK.search(w) and len(w) > 1:
            out += list(w)
        else:
            out.append(w)
    return out

def _sim(a, b, cache):
    if a == b:
        return 1.0
    k = (a, b)
    if k in cache:
        return cache[k]
    r = 0.0
    if len(a) >= 3 and len(b) >= 3 and abs(len(a) - len(b)) <= 3 and (a[0] == b[0] or a[-1] == b[-1]):
        q = difflib.SequenceMatcher(None, a, b).ratio()
        if q >= 0.74:
            r = 0.9 * q
    cache[k] = r
    return r

def align_lines(lines, words, lrc_times=None):
    """
    lines: [texto, ...]            (la letra, una por línea)
    words: [(inicio, fin, texto)]  (lo que Whisper oye)
    lrc_times: [t|None, ...]       (tiempos aproximados de LRCLIB, si los hay: solo para zonas que Whisper no oyó)
    Devuelve ([[t_inicio, texto, [cs por carácter], t_fin], ...], cobertura 0..1) o (None, cobertura)
    """
    # palabras de la letra (con su línea y su rango de caracteres sin espacios)
    LW = []  # (fold, line, c0, c1)
    for li, tx in enumerate(lines):
        pos = 0
        for w in tx.split(" "):
            if not w:
                continue
            n = len(list(w))
            LW.append([w, li, pos, pos + n])
            pos += n
    # tokens de la letra y de la voz
    LT, LK = [], []  # LT: fold del token; LK: índice en LW
    for k, (w, li, c0, c1) in enumerate(LW):
        parts = _tokens(w)
        for p in parts:
            f = _fold(p)
            if f:
                LT.append(f)
                LK.append(k)
    AT, AK = [], []
    for j, (s, e, t) in enumerate(words):
        for p in _tokens(t.strip()):
            f = _fold(p)
            if f:
                AT.append(f)
                AK.append(j)
    n, m = len(LT), len(AT)
    if n < 4 or m < 4:
        return None, 0.0
    cache = {}
    wt = lambda a: 0.55 if len(a) <= 2 else 1.0
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        Di, Dp, a = D[i], D[i - 1], LT[i - 1]
        wa = wt(a)
        for j in range(1, m + 1):
            b = Dp[j] if Dp[j] >= Di[j - 1] else Di[j - 1]
            s = _sim(a, AT[j - 1], cache)
            if s > 0:
                c = Dp[j - 1] + s * wa
                if c > b:
                    b = c
            Di[j] = b
    i, j, pairs = n, m, []
    while i > 0 and j > 0:
        s = _sim(LT[i - 1], AT[j - 1], cache)
        if s > 0 and abs(D[i][j] - (D[i - 1][j - 1] + s * wt(LT[i - 1]))) < 1e-9:
            pairs.append((i - 1, j - 1))
            i -= 1
            j -= 1
        elif D[i - 1][j] >= D[i][j - 1]:
            i -= 1
        else:
            j -= 1
    pairs.reverse()
    # ancla por palabra de la letra: primera coincidencia
    anc = {}
    for ti, tj in pairs:
        k = LK[ti]
        if k not in anc:
            anc[k] = words[AK[tj]]
    # filtrar coincidencias sueltas que no concuerdan con sus vecinas (estribillos parecidos, palabras comunes)
    if lrc_times is not None:
        ks = sorted(anc)
        off = {k: anc[k][0] - (lrc_times[LW[k][1]] or 0) for k in ks if lrc_times[LW[k][1]] is not None}
        keep = {}
        for idx, k in enumerate(ks):
            if k not in off:
                keep[k] = anc[k]
                continue
            near = [off[q] for q in ks[max(0, idx - 4): idx + 5] if q in off]
            near.sort()
            med = near[len(near) // 2]
            if abs(off[k] - med) <= 5.0:
                keep[k] = anc[k]
        anc = keep
    cov = len(anc) / max(1, len(LW))
    if cov < 0.25:
        return None, cov
    # tiempo de cada palabra de la letra
    N = len(LW)
    tw = [None] * N
    te = [None] * N
    for k, (s, e, t) in anc.items():
        tw[k] = s
        te[k] = max(e, s + 0.05)
    known = sorted(anc)
    RATE = 0.36
    first = {}
    for k, (w, li, c0, c1) in enumerate(LW):
        first.setdefault(li, k)
    def lrc_of(k):
        # tiempo aproximado de LRCLIB para esa palabra: el de su línea + lo que tarda en llegar a ella
        if lrc_times is None or lrc_times[LW[k][1]] is None:
            return None
        return lrc_times[LW[k][1]] + (k - first[LW[k][1]]) * 0.4
    # huecos
    prev = None
    for idx in range(len(known) + 1):
        a = known[idx - 1] if idx > 0 else None
        b = known[idx] if idx < len(known) else None
        lo = (a + 1) if a is not None else 0
        hi = b if b is not None else N
        if lo >= hi:
            continue
        cnt = hi - lo
        for q in range(lo, hi):
            t = None
            if a is not None and b is not None:
                t1, t2 = tw[a], tw[b]
                span = t2 - t1
                l1, l2 = lrc_of(a), lrc_of(b)
                if span / (b - a) <= 0.9:
                    t = t1 + span * (q - a) / (b - a)
                elif l1 is not None and l2 is not None and l2 > l1 and lrc_of(q) is not None:
                    t = t1 + (lrc_of(q) - l1) * span / (l2 - l1)
                else:
                    ra = t1 + (q - a) * RATE
                    rb = t2 - (b - q) * RATE
                    t = min(ra, rb) if ra > rb else (ra if (q - a) <= (b - q) else rb)
            elif a is not None:
                l1 = lrc_of(a)
                t = tw[a] + ((lrc_of(q) - l1) if (l1 is not None and lrc_of(q) is not None) else (q - a) * RATE)
            elif b is not None:
                l2 = lrc_of(b)
                t = tw[b] - ((l2 - lrc_of(q)) if (l2 is not None and lrc_of(q) is not None) else (b - q) * RATE)
            else:
                t = q * RATE
            tw[q] = t
    # monotonía
    for q in range(1, N):
        if tw[q] < tw[q - 1]:
            tw[q] = tw[q - 1]
    for q in range(N):
        nxt = tw[q + 1] if q + 1 < N else tw[q] + 0.6
        base = te[q] if te[q] is not None else tw[q] + 0.07 * max(1, LW[q][3] - LW[q][2])
        te[q] = min(max(base, tw[q] + 0.04), max(nxt, tw[q] + 0.04))
    # líneas
    out = []
    by_line = {}
    for k, (w, li, c0, c1) in enumerate(LW):
        by_line.setdefault(li, []).append(k)
    for li, tx in enumerate(lines):
        ks = by_line.get(li)
        if not ks:
            continue
        cs = []
        for k in ks:
            c0, c1 = LW[k][2], LW[k][3]
            cnt = max(1, c1 - c0)
            for z in range(cnt):
                cs.append(tw[k] + (te[k] - tw[k]) * z / cnt)
        t0 = cs[0]
        # fin de la línea: fin de su última palabra, sin pasar del inicio de la siguiente
        e = te[ks[-1]]
        out.append([round(t0, 2), tx, [max(0, int(round((c - t0) * 100))) for c in cs], round(e, 2)])
    for z in range(1, len(out)):
        if out[z][0] < out[z - 1][0]:
            out[z][0] = out[z - 1][0]
        if out[z - 1][3] > out[z][0]:
            out[z - 1][3] = out[z][0]
    return out, cov

# ───────────────────────── audio: espectro real y pulsos ─────────────────────────
def decode_mono(path, sr=22050):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError("ffmpeg no pudo leer el audio")
    return np.frombuffer(r.stdout, dtype=np.float32)

def audio_pack(x, sr=22050, fps=10, B=16):
    """Devuelve (bytes, n_frames, bpm, onsets). Cada fotograma = B bandas + nivel, 8 bits."""
    import numpy as np
    n = 2048
    hop = int(round(sr / fps))
    x = np.concatenate([np.zeros(n // 2, dtype=np.float32), x, np.zeros(n, dtype=np.float32)])
    nfr = (len(x) - n) // hop
    if nfr < 30:
        return None
    idx = np.arange(n)[None, :] + hop * np.arange(nfr)[:, None]
    raw = x[idx]
    rms = np.sqrt((raw ** 2).mean(axis=1))
    mag = np.abs(np.fft.rfft(raw * np.hanning(n), axis=1))
    fr = np.fft.rfftfreq(n, 1.0 / sr)
    edges = np.geomspace(40, min(14000, sr * 0.45), B + 1)
    bands = np.zeros((nfr, B))
    for b in range(B):
        mk = (fr >= edges[b]) & (fr < edges[b + 1])
        if not mk.any():
            mk[min(len(fr) - 1, int(np.searchsorted(fr, edges[b])))] = True
        bands[:, b] = np.log10(1 + mag[:, mk].mean(axis=1) * 8)
    lo = np.percentile(bands, 20, axis=0)
    hi = np.maximum(np.percentile(bands, 95, axis=0), lo + 1e-4)
    q = np.clip((bands - lo) / (hi - lo), 0, 1) ** 1.15
    p95 = max(float(np.percentile(rms, 95)), 1e-6)
    lev = np.clip(rms / p95, 0, 1) ** 1.5
    pack = np.concatenate([(q * 255).round(), (lev * 255).round()[:, None]], axis=1).astype(np.uint8)
    bpm, on = beats(x, sr)
    return pack.tobytes(), nfr, bpm, on

def beats(x, sr):
    import numpy as np
    n, hop = 1024, 512
    nfr = (len(x) - n) // hop
    if nfr < 60:
        return 120.0, []
    idx = np.arange(n)[None, :] + hop * np.arange(nfr)[:, None]
    mag = np.abs(np.fft.rfft(x[idx] * np.hanning(n), axis=1))
    kmax = max(2, int(150 / (sr / n)))
    env = np.sqrt((mag[:, :kmax] ** 2).sum(axis=1))
    d = np.maximum(0, np.diff(env, prepend=env[0]))
    fps = sr / hop
    mx = float(d.max()) or 1e-9
    best, bl = 0.0, 0
    for l in range(int(fps * 60 / 190), int(math.ceil(fps * 60 / 70)) + 1):
        s = float((d[:-l] * d[l:]).sum()) * math.exp(-0.5 * (math.log2(60 * fps / l / 118) / 0.7) ** 2)
        if s > best:
            best, bl = s, l
    bpm = 60 * fps / bl if bl else 120.0
    while bpm < 80:
        bpm *= 2
    while bpm > 170:
        bpm /= 2
    pre = np.concatenate([[0], np.cumsum(d)])
    W, gap = int(round(fps * 0.5)), int(round(fps * 0.2))
    on, last = [], -10 ** 9
    for f in range(2, nfr - 2):
        a0, b0 = max(0, f - W), min(nfr, f + W)
        mean = (pre[b0] - pre[a0]) / (b0 - a0)
        if d[f] > mean * 1.8 + mx * 0.06 and d[f] >= d[f - 1] and d[f] >= d[f + 1] and f - last >= gap:
            on.append([round((f * hop + n / 2) / sr - 0.03, 2), round(0.45 + 0.55 * min(1.0, float(d[f]) / (mx * 0.8)), 2)])
            last = f
    return round(bpm, 1), (on if len(on) >= 8 else [])

# ───────────────────────── colores del vídeo (para el ambient) ─────────────────────────
def color_pack(video, fps=2, W=8, H=4):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "fps=%d,scale=%d:%d:flags=area" % (fps, W, H), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return None
    fs = W * H * 3
    nfr = len(r.stdout) // fs
    if nfr < 4:
        return None
    arr = np.frombuffer(r.stdout[: nfr * fs], dtype=np.uint8).reshape(nfr, H, W, 3)
    v = ((arr[..., 0].astype(np.uint16) >> 3) << 10) | ((arr[..., 1].astype(np.uint16) >> 3) << 5) | (arr[..., 2].astype(np.uint16) >> 3)
    return v.astype("<u2").tobytes(), nfr

# ───────────────────────── Whisper ─────────────────────────
_HG = re.compile(r"[ᄀ-ᇿ㄰-㆏가-힯]")
_KANA = re.compile(r"[぀-ヿ]")

def transcribe(model, path, lines, lang=None):
    txt = " ".join(lines)
    if not lang:
        if _HG.search(txt):
            lang = "ko"
        elif _KANA.search(txt):
            lang = "ja"
    prompt = " ".join(lines[:4])[:220] if lines else None
    segs, info = model.transcribe(path, language=lang, word_timestamps=True, beam_size=5, vad_filter=False,
                                  condition_on_previous_text=False, initial_prompt=prompt)
    words = []
    halluc = re.compile(r"(subt[ií]tulos|amara\.org|gracias por ver|thanks for watching|suscr[ií]be|subscribe|sottotitoli|字幕|ご視聴)", re.I)
    for sg in segs:
        if (getattr(sg, "no_speech_prob", 0) or 0) > 0.7 and (getattr(sg, "avg_logprob", 0) or 0) < -0.8:
            continue
        if (getattr(sg, "avg_logprob", 0) or 0) < -1.5 or halluc.search(sg.text or ""):
            continue
        for w in (sg.words or []):
            t = (w.word or "").strip()
            if t:
                words.append((float(w.start), float(w.end), t))
    return words, getattr(info, "language", lang)

def asr_lines(words, maxw=9, gap=0.9):
    """Sin letra en LRCLIB: la propia transcripción de Whisper hace de letra (con los tiempos reales de cada palabra)."""
    groups, cur = [], []
    for w in words:
        if cur and (w[0] - cur[-1][1] > gap or len(cur) >= maxw):
            groups.append(cur)
            cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    out = []
    for ln in groups:
        cs = []
        for s, e, t in ln:
            n = max(1, len(t))
            cs += [s + (e - s) * z / n for z in range(n)]
        t0 = cs[0]
        out.append([round(t0, 2), " ".join(t for _, _, t in ln), [max(0, int(round((c - t0) * 100))) for c in cs], round(ln[-1][1], 2)])
    for z in range(1, len(out)):
        if out[z - 1][3] > out[z][0]:
            out[z - 1][3] = out[z][0]
    return out

# ───────────────────────── principal ─────────────────────────
def main():
    ap = argparse.ArgumentParser(description="Genera sync.json y sync.bin (letra exacta, espectro real y colores) para la web")
    ap.add_argument("--html", default="index.html")
    ap.add_argument("--out", default=".")
    ap.add_argument("--model", default="medium", help="tiny, base, small, medium, large-v3 (más grande = más preciso y más lento)")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--only", default="", help='texto que debe aparecer en "GRUPO|CANCIÓN" (sin distinguir mayúsculas)')
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true", help="rehacer también lo ya guardado")
    ap.add_argument("--no-lyrics", action="store_true")
    ap.add_argument("--no-asr", action="store_true", help="si LRCLIB no tiene la letra, NO usar la transcripción de Whisper como letra")
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--no-colors", action="store_true")
    ap.add_argument("--cookies-from-browser", default=None, help="chrome, firefox, edge… (si YouTube pide iniciar sesión)")
    ap.add_argument("--lang", default=None, help="forzar idioma de Whisper (es, ko, ja, en…)")
    a = ap.parse_args()

    songs = parse_db(a.html)
    seen, todo = set(), []
    for s in songs:
        k = s["g"] + "|" + s["s"]
        if k in seen:
            continue
        seen.add(k)
        if a.only and a.only.lower() not in k.lower():
            continue
        todo.append((k, s))
    print("Canciones en la base de datos:", len(seen), "· a procesar:", len(todo))

    jpath, bpath = os.path.join(a.out, "sync.json"), os.path.join(a.out, "sync.bin")
    idx = {"v": 1, "songs": {}}
    if os.path.exists(jpath) and not a.force:
        try:
            idx = json.load(open(jpath, encoding="utf-8"))
        except Exception:
            pass
    if a.force and a.only and os.path.exists(jpath):
        try:
            idx = json.load(open(jpath, encoding="utf-8"))
        except Exception:
            pass
    if a.force and not a.only and os.path.exists(bpath):
        os.remove(bpath)
    open(bpath, "ab").close()

    model = None
    if not a.no_lyrics:
        from faster_whisper import WhisperModel
        dev = a.device
        if dev == "auto":
            try:
                import ctranslate2
                dev = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
            except Exception:
                dev = "cpu"
        print("Cargando Whisper (%s) en %s…" % (a.model, dev))
        model = WhisperModel(a.model, device=dev, compute_type="float16" if dev == "cuda" else "int8")

    tmp = tempfile.mkdtemp(prefix="jd_sync_")
    done = 0
    try:
        for n, (key, s) in enumerate(todo, 1):
            if a.limit and done >= a.limit:
                break
            old = idx["songs"].get(key)
            need_l = not a.no_lyrics and (a.force or not old or ("l" not in old and (not old.get("nl") or (not a.no_asr and not old.get("at")))))
            need_a = not a.no_audio and (a.force or not old or "a" not in old)
            need_c = not a.no_colors and (a.force or not old or "c" not in old)
            if not (need_l or need_a or need_c):
                continue
            t0 = time.time()
            print("[%d/%d] %s" % (n, len(todo), key), flush=True)
            try:
                vid = s["v"] or (old or {}).get("id") or yt_search(s["g"], s["s"])
                if not vid:
                    print("    · sin vídeo: se salta")
                    continue
                path, dur = dl_audio(vid, tmp, a.cookies_from_browser)
                ent = dict(old or {})
                ent["id"], ent["d"] = vid, round(dur, 2)
                if need_l:
                    L = lrclib(s["g"], s["s"], dur)
                    res, words, lang = None, None, None
                    if not L:
                        print("    · LRCLIB no tiene letra")
                    else:
                        words, lang = transcribe(model, path, [x for _, x in L["lines"]], a.lang)
                        lt = [t for t, _ in L["lines"]] if L["synced"] else None
                        res, cov = align_lines([x for _, x in L["lines"]], words, lt)
                        if res:
                            ent["l"], ent["cov"] = res, round(cov, 2)
                            ent.pop("nl", None)
                            ent.pop("asr", None)
                            print("    · letra alineada: %d líneas, %d %% de palabras (%s)" % (len(res), round(cov * 100), lang))
                        else:
                            print("    · la voz no encaja con la letra (%d %%)" % round(cov * 100))
                    if not res:
                        ent["at"] = 1
                        if not a.no_asr:
                            if words is None:
                                words, lang = transcribe(model, path, [], a.lang)
                            al = asr_lines(words) if words else []
                            if len(al) >= 6:
                                ent["l"], ent["asr"] = al, 1
                                ent.pop("nl", None)
                                print("    · sin letra de LRCLIB: se usa lo que Whisper oye (%d líneas, %s)" % (len(al), lang))
                        if "l" not in ent:
                            ent["nl"] = 1
                chunks = []
                if need_a:
                    ap_ = audio_pack(decode_mono(path))
                    if ap_:
                        data, nfr, bpm, on = ap_
                        chunks.append(("a", data, {"n": nfr, "f": 10, "b": 17, "t": bpm, "on": on}))
                if need_c:
                    vp = dl_video_small(vid, tmp, a.cookies_from_browser)
                    cp = color_pack(vp) if vp else None
                    if cp:
                        data, nfr = cp
                        chunks.append(("c", data, {"n": nfr, "f": 2, "w": 8, "h": 4}))
                for kind, data, meta in chunks:
                    with open(bpath, "ab") as f:
                        meta["o"] = f.tell()
                        f.write(data)
                    ent[kind] = meta
                idx["songs"][key] = ent
                tj = jpath + ".tmp"
                json.dump(idx, open(tj, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
                os.replace(tj, jpath)
                done += 1
                print("    ✓ %.0f s" % (time.time() - t0))
            except KeyboardInterrupt:
                raise
            except Exception as e:
                print("    ✗", e)
            finally:
                for f in os.listdir(tmp):
                    try:
                        os.remove(os.path.join(tmp, f))
                    except Exception:
                        pass
    except KeyboardInterrupt:
        print("\nInterrumpido: lo ya guardado se conserva; vuelve a ejecutar para continuar.")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Listo. Canciones con datos:", len(idx["songs"]), "· sube sync.json y sync.bin a la raíz de GitHub.")

if __name__ == "__main__":
    main()
