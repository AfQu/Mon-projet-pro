"""Sapin de lumières floues (bokeh) dont chaque lumière est le symbole officiel AQ (arche or).

Fond #231F20, lumières or chaudes, étoile = grand symbole lumineux, texte aux couleurs AQ.
Le symbole n'est jamais redessiné : on utilise le PNG officiel (symbole-or.png), réduit et adouci.

Usage :
  python3 visuels/outils/sapin_aq.py dossier_de_sortie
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


def sapin(W, H, haut, rangs, pas, taille, graine=7):
    """Sapin aligné : rangée r = r+1 symboles, même taille, même espacement, centrés (en quinconce)."""
    rnd = random.Random(graine)
    acc = np.zeros((H, W, 3), np.float32)
    dy = pas * 0.87; bas = haut + 95 + (rangs - 1) * dy
    yy, xx = np.mgrid[0:H, 0:W]
    lueur = np.exp(-(((xx - W / 2) / (rangs * pas * 0.55)) ** 2 + ((yy - (haut + bas) / 2) / ((bas - haut) * 0.8)) ** 2))
    acc += lueur[..., None] * np.array([0.12, 0.06, 0.018], np.float32)
    for _ in range(12):  # quelques lumières très floues au loin, hors du sapin
        x = rnd.choice([rnd.uniform(40, W / 2 - rangs * pas / 2 - 40), rnd.uniform(W / 2 + rangs * pas / 2 + 40, W - 40)])
        ajoute(acc, lumiere(rnd.randint(70, 110), rnd.choice(TEINTES), 13, rnd.uniform(0.08, 0.14)), x, rnd.uniform(haut - 60, bas + 40))
    for r in range(rangs):
        y = haut + 95 + r * dy
        for k in range(r + 1):
            x = W / 2 + (k - r / 2) * pas
            ajoute(acc, lumiere(taille, rnd.choice(TEINTES), 1.3, rnd.uniform(0.7, 1.0)), x, y)
    ajoute(acc, lumiere(int(taille * 1.7), (255, 220, 150), 1.8, 1.2), W / 2, haut)  # étoile
    ajoute(acc, lumiere(int(taille * 1.7), (255, 200, 120), 10, 0.45), W / 2, haut)
    return acc, bas


def mesure(t, f):
    return ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength(t, font=f)


def espace(d, y, txt, f, couleur, pas, W):
    ws = [mesure(c, f) for c in txt]; x = (W - sum(ws) - pas * (len(txt) - 1)) / 2
    for c, w in zip(txt, ws): d.text((x, y), c, font=f, fill=couleur); x += w + pas


def centre(d, y, txt, f, couleur, W):
    d.text(((W - mesure(txt, f)) / 2, y), txt, font=f, fill=couleur)


def rendre(out, fmt, surtitre, titre, lignes, note, page=""):
    W, H = (1080, 1350) if fmt == "post" else (1080, 1920)
    if fmt == "post": haut, rangs, pas, taille, ys = 95, 9, 70, 56, 815
    else: haut, rangs, pas, taille, ys = 300, 10, 74, 60, 1230
    acc, bas = sapin(W, H, haut, rangs, pas, taille)
    fond = np.array(NOIR, np.float32) / 255
    img = fond[None, None] + acc * 1.15
    pic = img.max(axis=2, keepdims=True)
    img = np.where(pic > 1, img / np.maximum(pic, 1e-6) * (1 + np.log(np.maximum(pic, 1)) * 0.15), img)
    yy = np.mgrid[0:H, 0:W][0]
    vign = np.clip((yy - (bas + 30)) / 120, 0, 1)[..., None]
    img = img * (1 - vign) + fond[None, None] * vign
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    espace(d, ys, surtitre.upper(), font("n", 30, 600), OR, 7, W)
    centre(d, ys + 45, titre, font("s", 104), OR, W)
    f = font("n", 38, 500); y = ys + 185
    for l in lignes: centre(d, y, l, f, CLAIR, W); y += 52
    centre(d, y + 22, note, font("n", 29, 400), (190, 184, 175), W)
    yb = 1198 if fmt == "post" else H - 300
    d.line([(88, yb), (W - 88, yb)], fill=OR_ATT, width=2)
    espace(d, yb + 36, "AFFAIRES QUÉBEC", font("n", 28, 500), OR, 13, W)
    if page:
        fp = font("n", 26, 400); d.text((W - 88 - mesure(page, fp), yb + 38), page, font=fp, fill=(190, 184, 175))
    im.save(out)


if __name__ == "__main__":
    D = sys.argv[1] if len(sys.argv) > 1 else "."
    # Textes prévus pour le 24 déc. (visuels/2026-S52/contenu/s52-03 et s52-04)
    rendre(os.path.join(D, "01-sapin.png"), "post", "Affaires Québec", "Bonnes fêtes !",
           ["Merci aux entrepreneurs, aux organismes et aux", "partenaires qui ont avancé avec nous cette année."],
           "Rouba, Rénald et toute l\u2019équipe. On se retrouve en janvier.", "1/2 \u2192")
    rendre(os.path.join(D, "03-story-sapin.png"), "story", "Affaires Québec", "Bonnes fêtes !",
           ["Merci d\u2019avoir avancé avec nous cette année."], "On se retrouve en janvier.")
