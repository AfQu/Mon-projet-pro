"""Sapin de lumières floues (bokeh) dont chaque lumière est le symbole officiel AQ (arche or).

Fond #231F20, lumières or chaudes, étoile = grand symbole lumineux, texte aux couleurs AQ.
Le symbole n'est jamais redessiné : on utilise le PNG officiel (symbole-or.png), réduit et adouci.

Usage :
  python3 visuels/outils/sapin_aq.py sortie.png [post|story] "Titre" "Ligne 1" "Ligne 2"
"""
import os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel import font

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SYM = Image.open(os.path.join(RACINE, ".claude/skills/aq-creation-contenu/assets/logos/symbole-or.png")).convert("RGBA")
NOIR = (35, 31, 32); OR = (227, 167, 60); OR_ATT = (150, 120, 60); CLAIR = (232, 228, 220)
TEINTES = [(250, 190, 90), (240, 170, 60), (232, 150, 45), (255, 210, 130), (235, 135, 50)]


def lumiere(taille, teinte, flou, force):
    """Une lumière : le symbole officiel, teinté, flouté, avec un halo. Renvoie un tableau float (h, w, 3)."""
    s = SYM.resize((taille, int(taille * SYM.height / SYM.width)), Image.LANCZOS)
    a = s.getchannel("A")
    marge = int(taille * 0.6)
    c = Image.new("L", (s.width + 2 * marge, s.height + 2 * marge), 0); c.paste(a, (marge, marge))
    net = np.asarray(c.filter(ImageFilter.GaussianBlur(flou)), np.float32) / 255
    halo = np.asarray(c.filter(ImageFilter.GaussianBlur(taille * 0.28)), np.float32) / 255
    m = (np.clip(net * 1.1, 0, 1) + halo * 0.7) * force
    return m[..., None] * (np.array(teinte, np.float32)[None, None] / 255)


def ajoute(acc, L, cx, cy):
    h, w, _ = L.shape; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(acc.shape[1], x0 + w), min(acc.shape[0], y0 + h)
    if xa < xb and ya < yb:
        acc[ya:yb, xa:xb] += L[ya - y0:yb - y0, xa - x0:xb - x0]


def sapin(W, H, haut, bas, largeur, graine=7):
    rnd = random.Random(graine)
    acc = np.zeros((H, W, 3), np.float32)
    # lueur chaude derrière le sapin
    yy, xx = np.mgrid[0:H, 0:W]
    lueur = np.exp(-(((xx - W / 2) / (largeur * 0.9)) ** 2 + ((yy - (haut + bas) / 2) / ((bas - haut) * 0.75)) ** 2))
    acc += lueur[..., None] * np.array([0.14, 0.07, 0.02], np.float32)
    # lumières de fond, très floues (profondeur)
    for _ in range(16):
        ajoute(acc, lumiere(rnd.randint(70, 130), rnd.choice(TEINTES), rnd.uniform(10, 15), rnd.uniform(0.10, 0.18)),
               rnd.uniform(0, W), rnd.uniform(0, H))
    # lumières du sapin, en rangées qui s'élargissent vers le bas
    pts = []
    n_rangs = 15
    for r in range(n_rangs):
        f = (r + 0.5) / n_rangs; y = haut + 70 + f * (bas - haut - 70)
        demi = largeur / 2 * (0.12 + 0.88 * f)
        n = max(1, int(1 + f * 9))
        for k in range(n):
            x = W / 2 - demi + (k + rnd.uniform(0.15, 0.85)) * (2 * demi / n)
            pts.append((x, y + rnd.uniform(-12, 12), f))
    rnd.shuffle(pts)
    for x, y, f in pts:
        t = rnd.randint(44, 64)
        ajoute(acc, lumiere(t, rnd.choice(TEINTES), rnd.uniform(1.0, 2.6), rnd.uniform(0.6, 1.0)), x, y)
    # étoile : grand symbole très lumineux
    ajoute(acc, lumiere(118, (255, 220, 150), 2.0, 1.25), W / 2, haut)
    ajoute(acc, lumiere(118, (255, 200, 120), 10, 0.5), W / 2, haut)
    return acc


def mesure(t, f):
    return ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength(t, font=f)


def espace(d, y, txt, f, couleur, pas, W):
    ws = [mesure(c, f) for c in txt]; x = (W - sum(ws) - pas * (len(txt) - 1)) / 2
    for c, w in zip(txt, ws): d.text((x, y), c, font=f, fill=couleur); x += w + pas


def rendre(out, fmt, titre, l1, l2):
    W, H = (1080, 1350) if fmt == "post" else (1080, 1920)
    if fmt == "post": haut, bas, larg, yt = 140, 850, 620, 900
    else: haut, bas, larg, yt = 330, 1230, 720, 1300
    acc = sapin(W, H, haut, bas, larg)
    fond = np.array(NOIR, np.float32) / 255
    img = fond[None, None] + acc * 1.15
    pic = img.max(axis=2, keepdims=True)
    img = np.where(pic > 1, img / np.maximum(pic, 1e-6) * (1 + np.log(pic) * 0.15), img)  # garde la teinte or au lieu de blanchir
    yy = np.mgrid[0:H, 0:W][0]
    vign = np.clip((yy - (bas - 40)) / 220, 0, 1)[..., None]  # le bas redevient noir pour le texte
    img = img * (1 - vign) + fond[None, None] * vign
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    s = 112; f = font("s", s)
    d.text(((W - mesure(titre, f)) / 2, yt), titre, font=f, fill=OR)
    f2 = font("n", 40, 500)
    for k, l in enumerate([l1, l2]):
        d.text(((W - mesure(l, f2)) / 2, yt + 145 + k * 54), l, font=f2, fill=CLAIR)
    yb = H - 120 if fmt == "post" else H - 290
    d.line([(88, yb), (W - 88, yb)], fill=OR_ATT, width=2)
    espace(d, yb + 34, "AFFAIRES QUÉBEC", font("n", 30, 500), OR, 13, W)
    im.save(out)


if __name__ == "__main__":
    a = sys.argv
    rendre(a[1], a[2], a[3], a[4], a[5])
