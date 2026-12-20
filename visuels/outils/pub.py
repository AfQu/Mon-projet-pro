"""Publicité Reel « cartes cinétiques » Affaires Québec (1080x1920, 30 i/s).

Inspiré des pubs qui performent (aplats de couleur pleine, un mot géant par carte,
coupes rapides, gros bouton d'appel à l'action), dans la charte AQ :
fond noir #231F20 ou aplat or, Libre Caslon Display + DM Sans, jamais de bleu.

Usage :
  python3 visuels/outils/pub.py cartes.json sortie.mp4

cartes.json = liste de cartes :
  {"fond": "noir" | "or", "duree": 1.6,
   "lignes": [{"t": "Tu veux lancer", "taille": "s|m|l|xl", "police": "n|s", "accent": true, "surligne": true}],
   "pictos": [{"nom": "document", "x": 820, "y": 520, "taille": 220, "rot": -12}],
   "bouton": "Écris-nous PROJET", "note": "en message privé", "logo": true}
- taille : s = petite ligne sans-serif grasse ; m / l / xl = serif de plus en plus grand (xl = le mot qui frappe).
- accent : ligne en or sur fond noir. surligne : bandeau qui passe derrière le mot (noir sur or, or sur noir).
- La 1re carte est entièrement visible dès la 1re image (accroche).
- Coupes rapides : la carte suivante pousse la précédente (0,25 s). Musique synthétisée 128 BPM, libre de droits.
Zone utile : 250 à 1500 px (le bas est couvert par l'interface et le bouton Meta).
"""
import json, math, os, subprocess, sys, tempfile
import numpy as np, wave
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel
from reel import font, eo, back, eio, cl, W, H, FPS, LOGO, MARK, PICTOS

NOIR = (35, 31, 32); OR = (227, 167, 60); OR_FONCE = (209, 150, 46); CREME = (240, 234, 222)
NOIR_CLAIR = (52, 47, 48)
TAILLES = {"s": ("n", 66), "m": ("s", 140), "l": ("s", 190), "xl": ("s", 300)}
PUSH = 0.25  # durée de la poussée entre deux cartes


def _mesure(txt, f):
    return ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength(txt, font=f)


def _police(l):
    kind, s = TAILLES[l.get("taille", "m")]
    kind = l.get("police", kind)
    w = 700 if kind == "n" else 400
    while s > 50 and _mesure(l["t"], font(kind, s, w)) > 910: s -= 6
    return font(kind, s, w), s


def _tuile(txt, f, couleur, surligne=None, p_sur=1.0):
    """Ligne rendue sur un calque transparent (avec bandeau surligné éventuel)."""
    tw = int(_mesure(txt, f)); asc, desc = f.getmetrics(); h = asc + desc
    pad = 34 if surligne else 6
    tu = Image.new("RGBA", (tw + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(tu)
    if surligne and p_sur > 0:
        d.rectangle([0, int(pad * 0.6), int((tw + 2 * pad) * eo(p_sur)), h + 2 * pad - int(pad * 0.4)], fill=surligne + (255,))
    d.text((pad, pad), txt, font=f, fill=couleur + (255,))
    return tu


def _etoile(d, cx, cy, r, couleur):
    k = r * 0.22
    d.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)], fill=couleur)


def decor(img, carte, t, idx):
    """Aplat + grandes courbes qui dérivent + étincelles qui scintillent."""
    or_ = carte.get("fond") == "or"
    img.paste((OR if or_ else NOIR) + (255,), (0, 0, W, H))
    d = ImageDraw.Draw(img)
    c = OR_FONCE if or_ else NOIR_CLAIR
    s = 1 if idx % 2 == 0 else -1
    # deux grands disques décalés (effet « vagues » des aplats)
    R = 900; cx = int(W * (0.95 if s > 0 else 0.05) + 40 * math.sin(t * 0.9)); cy = int(-250 + 30 * t)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=c)
    R2 = 700; cx2 = int(W * (0.1 if s > 0 else 0.9) - 30 * t); cy2 = int(H + 260 - 20 * math.sin(t))
    d.ellipse([cx2 - R2, cy2 - R2, cx2 + R2, cy2 + R2], fill=c)
    if not or_:  # symbole AQ en filigrane
        mw = 1300; m = MARK.resize((mw, int(MARK.height * mw / MARK.width)), Image.BILINEAR)
        m.putalpha(m.getchannel("A").point(lambda v: int(v * 0.06)))
        img.alpha_composite(m, (int(W - mw * 0.55 + t * 8), int(H - m.height * 0.75 - t * 10)))
    et = CREME if or_ else OR
    for k, (x, y, r) in enumerate([(150, 330, 34), (930, 280, 22), (880, 1420, 30), (120, 1380, 18), (990, 760, 14)]):
        sc = 0.55 + 0.45 * math.sin(t * 5 + k * 1.7)
        _etoile(d, x, y, r * sc, et + (255,))


def _picto(img, nom, cx, cy, taille, rot, couleur, p):
    if p <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    reel.trace(lay, nom, 1.0, W / 2, H / 2, taille=taille, ep=8)
    bb = lay.getbbox()
    if not bb: return
    ic = lay.crop(bb); a = ic.getchannel("A")
    ic = Image.new("RGBA", ic.size, couleur + (255,)); ic.putalpha(a)
    sc = 0.4 + 0.6 * back(p)
    ic = ic.resize((max(1, int(ic.width * sc)), max(1, int(ic.height * sc))), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(ic, (int(cx - ic.width / 2), int(cy - ic.height / 2)))


def _bouton(img, txt, cy, p, t, fond_or):
    if p <= 0: return
    f = font("n", 58, 800); tw = _mesure(txt + "  →", f); w = int(tw + 120); h = 132
    puls = 1 + 0.035 * max(0, math.sin((t) * 6)) if p >= 1 else 1
    sc = (0.5 + 0.5 * back(p)) * puls
    bfond = NOIR if fond_or else OR; btxt = OR if fond_or else NOIR
    b = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bfond + (255,))
    asc, desc = f.getmetrics()
    d.text(((w - tw) / 2, (h - asc - desc) / 2 + 4), txt + "  →", font=f, fill=btxt + (255,))
    b = b.resize((int(w * sc), int(h * sc)), Image.LANCZOS)
    img.alpha_composite(b, (int(W / 2 - b.width / 2), int(cy - b.height / 2)))


def carte(img, c, lt, t, idx):
    decor(img, c, t, idx)
    or_ = c.get("fond") == "or"
    base = NOIR if or_ else CREME
    for pc in c.get("pictos", []):
        coul = NOIR if or_ else OR
        bob = 14 * math.sin(t * 3 + pc.get("x", 0))
        _picto(img, pc["nom"], pc["x"], pc["y"] + bob, pc.get("taille", 220), pc.get("rot", 0) + 4 * math.sin(t * 2), coul, (lt - pc.get("t", 0.1)) / 0.45)
    # mise en page verticale des lignes
    lignes = c.get("lignes", []); polices = [_police(l) for l in lignes]
    hs = [int(s * (1.0 if l.get("taille", "m") == "s" else 1.02)) + (75 if l.get("surligne") else 0) for l, (f, s) in zip(lignes, polices)]
    gap = 18; tot = sum(hs) + gap * (len(hs) - 1)
    y = c.get("centre", 860) - tot // 2
    st = c.get("cadence", 0.16)
    for k, (l, (f, s)) in enumerate(zip(lignes, polices)):
        p = (lt - l.get("delai", 0.05 + st * k)) / 0.32
        if p > 0:
            coul = base
            if l.get("accent"): coul = NOIR if or_ else OR
            sur = None
            if l.get("surligne"):
                sur = NOIR if or_ else OR; coul = OR if or_ else NOIR
            tu = _tuile(l["t"], f, coul, sur, cl((lt - l.get("delai", 0.05 + st * k) - 0.05) / 0.25))
            big = l.get("taille") == "xl"
            sc = (0.55 + 0.45 * back(p)) if big else (0.85 + 0.15 * eo(p))
            if big and p >= 1: sc *= 1 + 0.015 * math.sin(lt * 7)
            tu2 = tu.resize((max(1, int(tu.width * sc)), max(1, int(tu.height * sc))), Image.LANCZOS)
            a = cl(p * 2.5)
            if a < 1: tu2.putalpha(tu2.getchannel("A").point(lambda v: int(v * a)))
            dy = 0 if big else int((1 - eo(p)) * 50)
            img.alpha_composite(tu2, (int(W / 2 - tu2.width / 2), int(y + hs[k] / 2 - tu2.height / 2 + dy)))
        y += hs[k] + gap
    yb = y + 70
    if c.get("logo"):
        lw = 640; L = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
        p = (lt - 0.05) / 0.4; s2 = 0.7 + 0.3 * back(p)
        L = L.resize((int(L.width * s2), int(L.height * s2)), Image.LANCZOS)
        L.putalpha(L.getchannel("A").point(lambda v: int(v * cl(p * 2))))
        img.alpha_composite(L, (int(W / 2 - L.width / 2), int(c.get("y_logo", 420) - L.height / 2)))
    if c.get("bouton"):
        _bouton(img, c["bouton"], c.get("y_bouton", yb + 60), (lt - c.get("t_bouton", 0.45)) / 0.4, t, or_)
        yb += 200
    if c.get("note"):
        f = font("n", 46, 500); p = cl((lt - c.get("t_bouton", 0.45) - 0.3) / 0.3)
        tu = _tuile(c["note"], f, NOIR if or_ else CREME)
        tu.putalpha(tu.getchannel("A").point(lambda v: int(v * p)))
        img.alpha_composite(tu, (int(W / 2 - tu.width / 2), int(c.get("y_bouton", yb - 140) + 110)))
    if c.get("signature", not c.get("logo")):
        f = font("n", 32, 600); tu = _tuile("AFFAIRES QUÉBEC", f, NOIR if or_ else OR)
        img.alpha_composite(tu, (int(W / 2 - tu.width / 2), 1530))


def musique(T, cuts, out):
    """Boucle électro 128 BPM dès la 1re seconde, souffle sur chaque coupe."""
    SR = 44100; N = int(SR * T); o = np.zeros(N); beat = 60 / 128
    def add(sig, s):
        i = int(s * SR); j = min(N, i + len(sig))
        if i < N: o[i:j] += sig[:j - i]
    nf = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    rng = np.random.default_rng(3)
    for b in range(int(T / beat) + 1):
        s = b * beat; ch = prog[(b // 4) % 4]
        tk = np.arange(int(0.25 * SR)) / SR; fr = 45 + 120 * np.exp(-tk * 35)
        add(0.55 * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tk * 10), s)
        th = np.arange(int(0.04 * SR)) / SR; nz = np.diff(np.concatenate([[0], rng.standard_normal(len(th))]))
        add(0.06 * nz * np.exp(-th * 90), s + beat / 2)
        if b % 2 == 1:
            tc = np.arange(int(0.15 * SR)) / SR; add(0.12 * rng.standard_normal(len(tc)) * np.exp(-tc * 25), s)
        tb = np.arange(int(beat * SR)) / SR
        add(0.2 * np.sin(2 * np.pi * nf(ch[0] - 24) * tb) * np.exp(-tb * 4), s + beat / 2)
        for k in range(2):
            tp = np.arange(int(0.2 * SR)) / SR; m = ch[(b * 2 + k) % 3] + 12
            add(0.06 * (np.sin(2 * np.pi * nf(m) * tp) + 0.4 * np.sin(4 * np.pi * nf(m) * tp)) * np.exp(-tp * 16), s + k * beat / 2)
    for c in cuts:  # souffle (bruit filtré qui monte) juste avant la coupe
        tw = np.arange(int(0.25 * SR)) / SR; nz = np.convolve(rng.standard_normal(len(tw)), np.ones(8) / 8, "same")
        add(0.18 * nz * (tw / 0.25) ** 2, c - 0.25)
    o[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))
    o = o / (np.abs(o).max() + 1e-9) * 0.85
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype(np.int16).tobytes())


def main(path, out):
    cartes = json.load(open(path))
    starts, t = [], 0.0
    for c in cartes: starts.append(t); t += float(c.get("duree", 1.6))
    T = t; cuts = starts[1:]; tmp = tempfile.mkdtemp()
    def rendu(i, lt, t):
        im = Image.new("RGBA", (W, H)); c = cartes[i]
        if i == 0: lt += 5.0  # accroche complète dès la 1re image
        carte(im, c, lt, t, i); return im
    for fr in range(int(round(T * FPS))):
        t = fr / FPS; n = sum(t >= c for c in cuts); lt = t - starts[n]
        img = rendu(n, lt, t)
        if n > 0 and lt < PUSH:  # poussée : la nouvelle carte arrive par la droite
            u = eio(lt / PUSH); prev = rendu(n - 1, t - starts[n - 1], t)
            frame = Image.new("RGBA", (W, H)); dx = int(u * W)
            frame.alpha_composite(prev, (-dx, 0)); frame.alpha_composite(img, (W - dx, 0)); img = frame
        img.convert("RGB").save(f"{tmp}/{fr:04d}.png")
    wav = os.path.join(tmp, "m.wav"); musique(T, cuts, wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%04d.png", "-i", wav,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-b:v", "2200k", "-maxrate", "2600k", "-bufsize", "4400k",
                    "-preset", "slow", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(f"OK : {out} ({T:.1f} s) — images dans {tmp}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
