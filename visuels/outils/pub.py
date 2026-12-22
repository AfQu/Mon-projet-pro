"""Publicité Reel Affaires Québec : identité de marque AQ, rythme publicitaire (1080x1920, 30 i/s).

Identité (références/marque.md) : fond noir chaud #231F20 et arche AQ en filigrane, titres serif or
(Libre Caslon Display) centrés, textes DM Sans, filet or fin, signature « A F F A I R E S  Q U É B E C »,
logo officiel en fin (jamais redessiné), beaucoup d'espace, jamais de bleu.
Rythme (inspiré des pubs qui performent) : une idée par carte, cartes de 1 à 2 s calées sur le tempo
(120 BPM, 1 temps = 0,5 s), coupes franches sur le temps, un mot clé plus grand souligné d'un filet or,
musique présente dès la 1re seconde, effets sonores vidIQ (visuels/outils/sons), appel à l'action répété à la fin, 12 s environ pour boucler.

Usage :
  python3 visuels/outils/pub.py cartes.json sortie.mp4

cartes.json = liste de cartes :
  {"duree": 1.5, "transition": "coupe" | "volet",
   "surtitre": "ÇA TE PARLE ?",
   "lignes": [{"t": "Tu veux lancer", "taille": "s|m|l|xl", "cle": true, "delai": 0.2}],
   "logo": true, "action": "ÉCRIS-NOUS « PROJET »", "note": "en message privé", "mention": "Personnage fictif"}
- taille : s = DM Sans clair ; m / l / xl = serif or de plus en plus grand.
- cle : mot clé (filet or qui se trace dessous, petite pulsation sur le temps).
- La 1re carte est entièrement visible dès la 1re image (accroche).
Zone utile : 250 à 1500 px (le bas est couvert par l'interface et le bouton Meta).
"""
import json, math, os, subprocess, sys, tempfile
import numpy as np, wave
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel
from reel import font, eo, back, eio, cl, W, H, FPS, LOGO, MARK

NOIR = (35, 31, 32); OR = (227, 167, 60); OR_ATT = (150, 120, 60); CLAIR = (232, 228, 220)
TAILLES = {"s": ("n", 54), "m": ("s", 120), "l": ("s", 160), "xl": ("s", 230)}
BPM = 120; TEMPS = 60 / BPM


def _mesure(txt, f):
    return ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength(txt, font=f)


def _police(l):
    kind, s = TAILLES[l.get("taille", "m")]
    w = 500 if kind == "n" else 400
    while s > 40 and _mesure(l["t"], font(kind, s, w)) > 900: s -= 4
    return font(kind, s, w), s


def _tuile(txt, f, couleur, espace=0):
    asc, desc = f.getmetrics()
    if espace:
        ws = [_mesure(c, f) for c in txt]; tw = int(sum(ws) + espace * (len(txt) - 1))
    else:
        tw = int(_mesure(txt, f))
    tu = Image.new("RGBA", (tw + 12, asc + desc + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(tu)
    if espace:
        x = 6
        for c, w in zip(txt, ws): d.text((x, 6), c, font=f, fill=couleur + (255,)); x += w + espace
    else:
        d.text((6, 6), txt, font=f, fill=couleur + (255,))
    return tu


def _colle(img, tu, cx, cy, a=1.0, sc=1.0):
    if sc != 1.0: tu = tu.resize((max(1, int(tu.width * sc)), max(1, int(tu.height * sc))), Image.LANCZOS)
    if a < 1: tu.putalpha(tu.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(tu, (int(cx - tu.width / 2), int(cy - tu.height / 2)))


def fond(img, t):
    img.paste(NOIR + (255,), (0, 0, W, H))
    reel.fond(img, t)  # arche AQ en filigrane, qui dérive lentement (comme les Reels de la page)


def signature(img):
    d = ImageDraw.Draw(img)
    d.line([(W / 2 - 440, 1540), (W / 2 + 440, 1540)], fill=OR_ATT, width=2)
    _colle(img, _tuile("AFFAIRES QUÉBEC", font("n", 34), OR, espace=14), W / 2, 1600)


_IMG = {}
def _illustration(img, c, lt):
    """Illustration (dessin or sur noir) en haut de carte : bords fondus dans le fond, zoom lent, apparition douce.
    Clés : "image" (chemin relatif au JSON), "y_image" (centre, 640), "l_image" (largeur, 860),
    "fondu_image" (false pour enchaîner sans fondu quand la carte précédente montre la même image), "zoom_depart"."""
    k = (c["image"], c.get("l_image", 860))
    if k not in _IMG:
        im = Image.open(c["image"]).convert("RGBA"); lw = k[1]
        im = im.resize((lw, int(im.height * lw / im.width)), Image.LANCZOS)
        m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m); b = 90
        for i in range(b):  # masque : bords progressivement transparents
            dm.rectangle([i, i, im.width - 1 - i, im.height - 1 - i], fill=int(255 * (i / b) ** 1.5))
        im.putalpha(m); _IMG[k] = im
    im = _IMG[k]; z = c.get("zoom_depart", 1.0) + 0.025 * lt
    a = 1.0 if c.get("fondu_image") is False else cl(lt / 0.45)
    _colle(img, im.copy(), W / 2, c.get("y_image", 640), a=a, sc=z)


def carte(img, c, lt, t):
    fond(img, t)
    if c.get("image"): _illustration(img, c, lt)
    d = ImageDraw.Draw(img)
    y0 = c.get("haut", None)
    if c.get("logo"):
        p = (lt - 0.05) / 0.5; lw = 700
        L = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
        _colle(img, L, W / 2, 470, a=cl(p * 2), sc=0.85 + 0.15 * eo(p))
        y0 = y0 or 720
    if c.get("surtitre"):
        _colle(img, _tuile(c["surtitre"], font("n", 34), OR, espace=12), W / 2, c.get("y_surtitre", 330), a=cl(lt / 0.25))
    if c.get("picto"):  # icône or tracée trait par trait (pictos des Reels Concept)
        reel.trace(img, c["picto"], eio((lt - 0.05) / 0.6), W / 2, c.get("y_picto", 520), taille=c.get("taille_picto", 260), ep=8)
    lignes = c.get("lignes", []); pol = [_police(l) for l in lignes]
    hs = [int(s * (1.25 if l.get("taille", "m") == "s" else 1.02)) + (40 if l.get("cle") else 0) for l, (f, s) in zip(lignes, pol)]
    tot = sum(hs) + 14 * (len(hs) - 1)
    y = y0 if y0 else c.get("centre", 860) - tot // 2
    for k, (l, (f, s)) in enumerate(zip(lignes, pol)):
        dl = l.get("delai", 0.05 + 0.15 * k); p = (lt - dl) / 0.3
        if p > 0:
            coul = CLAIR if l.get("taille", "m") == "s" else OR
            tu = _tuile(l["t"], f, coul)
            sc = 1.0
            if l.get("cle"):  # pulsation légère sur chaque temps
                ph = (t % TEMPS) / TEMPS; sc = 1 + 0.025 * math.exp(-ph * 6) if p >= 1 else 0.92 + 0.08 * back(p)
            cy = y + (hs[k] - (40 if l.get("cle") else 0)) / 2 + (1 - eo(p)) * 40
            _colle(img, tu, W / 2, cy, a=cl(p * 2), sc=sc)
            if l.get("cle"):  # filet or tracé sous le mot clé
                q = eo((lt - dl - 0.25) / 0.35); Lw = int(min(tu.width, 700) * q)
                yy = y + hs[k] - 26
                if Lw > 0: d.rectangle([W / 2 - Lw / 2, yy, W / 2 + Lw / 2, yy + 5], fill=OR)
        y += hs[k] + 14
    if c.get("action"):
        ta = c.get("t_action", 0.5); p = (lt - ta) / 0.35
        if p > 0:
            f = font("n", 46, 600); tu = _tuile(c["action"], f, OR, espace=6)
            bw, bh = tu.width + 110, 128; yb = c.get("y_action", y + 90)
            a = cl(p * 2)
            box = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); db = ImageDraw.Draw(box)
            db.rectangle([0, 0, bw - 1, bh - 1], outline=OR + (255,), width=3)
            box.alpha_composite(tu, ((bw - tu.width) // 2, (bh - tu.height) // 2 + 3))
            ph = (t % TEMPS) / TEMPS; sc = (0.94 + 0.06 * eo(p)) * (1 + 0.02 * math.exp(-ph * 6) if p >= 1 else 1)
            _colle(img, box, W / 2, yb, a=a, sc=sc)
            if c.get("note"):
                _colle(img, _tuile(c["note"], font("n", 42), CLAIR), W / 2, yb + 130, a=cl((lt - ta - 0.3) / 0.3))
    if c.get("mention"):  # petite mention (ex. « Personnage fictif »)
        _colle(img, _tuile(c["mention"], font("n", 30), OR_ATT), W / 2, 1500, a=cl(lt / 0.3))
    if not c.get("logo"): signature(img)


SONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sons")


def _son(nom, SR=44100):
    """Effet de la bibliothèque vidIQ (visuels/outils/sons), en mono 44,1 kHz."""
    with wave.open(os.path.join(SONS, nom + ".wav")) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype={2: np.int16, 4: np.int32}[sw]).astype(float)
    x = x.reshape(-1, ch).mean(axis=1) / (2 ** (8 * sw - 1))
    return np.interp(np.arange(0, len(x) * SR / sr) * sr / SR, np.arange(len(x)), x)


def musique(T, cuts, out, cartes=None, starts=None):
    """Pulsation 120 BPM dès la 1re seconde (grosse caisse, charleston, basse, arpège), accent sur chaque coupe."""
    SR = 44100; N = int(SR * T); o = np.zeros(N); b_ = TEMPS
    def add(sig, s):
        i = int(s * SR); j = min(N, i + len(sig))
        if 0 <= i < N: o[i:j] += sig[:j - i]
    nf = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    rng = np.random.default_rng(3)
    for b in range(int(T / b_) + 1):
        s = b * b_; ch = prog[(b // 4) % 4]
        tk = np.arange(int(0.25 * SR)) / SR; fr = 45 + 110 * np.exp(-tk * 35)
        add(0.55 * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tk * 10), s)
        th = np.arange(int(0.04 * SR)) / SR; nz = np.diff(np.concatenate([[0], rng.standard_normal(len(th))]))
        add(0.05 * nz * np.exp(-th * 90), s + b_ / 2)
        tb = np.arange(int(b_ * SR)) / SR
        add(0.2 * np.sin(2 * np.pi * nf(ch[0] - 24) * tb) * np.exp(-tb * 4), s + b_ / 2)
        tp = np.arange(int(1.0 * SR)) / SR
        if b % 4 == 0:  # nappe douce
            add(0.04 * sum(np.sin(2 * np.pi * nf(m) * tp) for m in ch) * np.minimum(1, tp / 0.2) * np.exp(-tp * 1.5), s)
        for k in range(2):
            tq = np.arange(int(0.2 * SR)) / SR; m = ch[(b * 2 + k) % 3] + 12
            add(0.05 * (np.sin(2 * np.pi * nf(m) * tq) + 0.4 * np.sin(4 * np.pi * nf(m) * tq)) * np.exp(-tq * 16), s + k * b_ / 2)
    if os.path.isdir(SONS) and cartes:  # effets vidIQ : whoosh sur les coupes, impact sur le mot clé, pop sur l'appel à l'action
        wh, sw_, im, po = _son("whoosh"), _son("swish"), _son("impact"), _son("pop")
        for k, c in enumerate(cuts, 1):
            add(0.5 * (wh if cartes[k].get("transition") == "volet" else sw_), c - 0.18)
        for c, st in zip(cartes, starts):
            for j, l in enumerate(c.get("lignes", [])):
                if l.get("cle") and st > 0: add(0.45 * im, st + l.get("delai", 0.05 + 0.15 * j))
            if c.get("action"): add(0.4 * po, st + c.get("t_action", 0.5))
    else:
        for c in cuts:  # petit impact grave + souffle bref sur chaque coupe
            ti = np.arange(int(0.4 * SR)) / SR; add(0.35 * np.sin(2 * np.pi * 55 * ti) * np.exp(-ti * 6), c)
            tw = np.arange(int(0.2 * SR)) / SR; nz = np.convolve(rng.standard_normal(len(tw)), np.ones(8) / 8, "same")
            add(0.12 * nz * (tw / 0.2) ** 2, c - 0.2)
    o[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))
    o = o / (np.abs(o).max() + 1e-9) * 0.85
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype(np.int16).tobytes())


def main(path, out):
    cartes = json.load(open(path)); base = os.path.dirname(os.path.abspath(path))
    for c in cartes:
        if c.get("image"): c["image"] = os.path.join(base, c["image"])
    starts, t = [], 0.0
    for c in cartes: starts.append(t); t += float(c.get("duree", 1.5))
    T = t; cuts = starts[1:]; tmp = tempfile.mkdtemp()
    for fr in range(int(round(T * FPS))):
        t = fr / FPS; n = sum(t >= c for c in cuts); lt = t - starts[n]
        img = Image.new("RGBA", (W, H))
        carte(img, cartes[n], lt + (5.0 if n == 0 else 0), t)  # accroche complète dès la 1re image
        for k, c in enumerate(cuts, 1):  # volet or de la marque, rapide (0,4 s), sur les coupes qui le demandent
            u = (t - (c - 0.2)) / 0.4
            if cartes[k].get("transition") == "volet" and 0 <= u <= 1: reel.transition(img, "volet", u)
        if t > T - 0.4: img.alpha_composite(Image.new("RGBA", (W, H), NOIR + (int(255 * cl((t - (T - 0.4)) / 0.4)),)))
        img.convert("RGB").save(f"{tmp}/{fr:04d}.png")
    wav = os.path.join(tmp, "m.wav"); musique(T, cuts, wav, cartes, starts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%04d.png", "-i", wav,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-b:v", "2200k", "-maxrate", "2600k", "-bufsize", "4400k",
                    "-preset", "slow", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(f"OK : {out} ({T:.1f} s) — images dans {tmp}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
