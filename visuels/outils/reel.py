"""Reel motion design Affaires Québec — copie adaptée du skill aq-creation-contenu
(signature remontée hors des 250 px du bas, assets de visuels/assets).
 (1080x1920, 30 i/s, H.264 + AAC).

Usage :
  python3 visuels/outils/reel.py scenes.json sortie.mp4

scenes.json = liste de scènes (4 s chacune par défaut, clé "duree" pour changer) :
[
  {"type": "titre", "lignes": ["On arrive."], "sous": ["Le pont entre votre vision", "et la réalité locale"], "filet": true},
  {"type": "titre", "lignes": ["Un projet", "d'entreprise", "au Québec ?"], "sous": ["Structure  ·  financement  ·  réseau", "Nous ouvrons les bonnes portes."]},
  {"type": "pile", "mots": ["Structurer.", "Financer.", "Démontrer."], "pied": "affairesquebec.ca"},
  {"type": "logo", "accroche": "QUELQUE CHOSE COMMENCE", "petit": "RENDEZ-VOUS LE", "grand": "JJ.MM.AA", "note": "19 h · heure de Montréal · en ligne"}
]
Formes ajoutées pour varier : "compteur" (chiffre qui défile), "liste" (cases cochées une à une),
  "machine" (question tapée, curseur, puis réponse), "mythe" (idée reçue barrée, puis la réalité).
  Exemples : {"type": "compteur", "prefixe": "Plus de", "valeur": 450, "label": ["conseillers", "dans les MRC"], "source": "Source : …"}
             {"type": "liste", "titre": "…", "items": ["…", "…"]}
             {"type": "machine", "surtitre": "QUESTION", "texte": "…", "reponse": "…"}
             {"type": "mythe", "mythe": "…", "realite": "…"}
  "messages" : conversation façon messagerie (style du Reel « problématique ») :
             {"type": "messages", "contact": "Ta banque", "messages": [{"de": "moi", "texte": "…"}, {"de": "eux", "texte": "…"}]}
  "picto" : icône or tracée trait par trait (camion, carte, village, route, immeuble, feuille, document, recyclage, pave, flocon, cintre, boutique, sac, boite, tablette, laveuse, tasse), puis surtitre, titre et texte.
             {"type": "picto", "icone": "camion", "surtitre": "LE CONCEPT", "titre": "…", "texte": "…"}
Transitions (clé "transition" de la scène qui arrive) : volet (défaut), fondu, glisse, cercle, coupe. Musique : musique.py (synthétisée, libre de droits).
Dépendances : Pillow, ffmpeg. Toujours contrôler quelques images clés avant de livrer.
"""
import json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
W, H, FPS = 1080, 1920, 30
BG = (35, 31, 32); GOLD = (228, 168, 58); DIM = (150, 120, 60); SUB = (228, 168, 58)
if os.environ.get("AQ_OR"):  # ex. AQ_OR=E6AD19 : or demandé pour un Reel précis (jamais de bleu)
    GOLD = SUB = tuple(int(os.environ["AQ_OR"].lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
BEAT = 0.5
SERIF = os.path.join(ASSETS, "fonts", "LibreCaslonDisplay-Regular.ttf")
SANS = os.path.join(ASSETS, "fonts", "DMSans[opsz,wght].ttf")
LOGO = Image.open(os.path.join(ASSETS, "logo-3-2-fond-sombre.png"))
MARK = Image.open(os.path.join(ASSETS, "symbole-or.png"))

cl = lambda x: max(0, min(1, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x): x = cl(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def eio(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
_FC = {}
def font(kind, s, w=400):
    k = (kind, s, w)
    if k not in _FC:
        if kind == "s": _FC[k] = ImageFont.truetype(SERIF, s)
        else:
            f = ImageFont.truetype(SANS, s)
            try: f.set_variation_by_axes([14, w])
            except Exception: pass
            _FC[k] = f
    return _FC[k]

def fit_serif(lines, maxw=960, start=220):
    s = start
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    while s > 80 and max(d.textlength(l, font=font("s", s)) for l in lines) > maxw: s -= 6
    return s

def reveal(img, txt, f, y, p, color=GOLD, spacing=0, scale=1.0):
    if p <= 0: return
    tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    if spacing:
        ws = [d.textlength(c, font=f) for c in txt]; x = (W - sum(ws) - spacing * (len(txt) - 1)) / 2
        for c, w in zip(txt, ws): d.text((x, 60), c, font=f, fill=color); x += w + spacing
    else:
        d.text(((W - d.textlength(txt, font=f)) / 2, 60), txt, font=f, fill=color)
    bb = tmp.getbbox()
    if not bb: return
    crop = tmp.crop((0, 0, W, bb[3] + 10))
    if scale != 1.0:
        nw, nh = int(W * scale), int(crop.height * scale); r = crop.resize((nw, nh), Image.LANCZOS)
        crop = Image.new("RGBA", (W, nh), (0, 0, 0, 0)); crop.alpha_composite(r, ((W - nw) // 2, 0))
    h = crop.height; off = int((1 - back(p)) * h * 0.9)
    win = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    if abs(off) < h: win.alpha_composite(crop, (0, off))
    win.putalpha(win.getchannel("A").point(lambda v: int(v * cl(p * 1.6))))
    img.alpha_composite(win, (0, int(y - 60)))

def filet(img, y, p, w=520, th=4):
    if p <= 0: return
    L = int(w * eo(p)); ImageDraw.Draw(img).rectangle([(W - L) / 2, y, (W + L) / 2, y + th], fill=GOLD)

def fond(img, t):
    s = 1.0 + 0.012 * t; mw = int(1500 * s); mh = int(MARK.height * mw / MARK.width)
    m = MARK.resize((mw, mh), Image.BILINEAR); m.putalpha(m.getchannel("A").point(lambda v: int(v * 0.07)))
    img.alpha_composite(m, (int(W - mw * 0.62 + t * 6), int(H - mh * 0.72 - t * 8)))

def pied(img, t):
    L = int(880 * eo((t - 0.2) / 1.2)); ImageDraw.Draw(img).line([((W - L) / 2, 1540), ((W + L) / 2, 1540)], fill=DIM, width=2)
    reveal(img, "AFFAIRES QUÉBEC", font("n", 34), 1580, eo((t - 0.6) / 0.8), spacing=14)

def scene(img, sc, lt):
    ty = sc["type"]
    if ty == "titre":
        lignes = sc["lignes"]; s = fit_serif(lignes, start=220 if len(lignes) == 1 else 175)
        lh = int(s * 0.97); y0 = 860 - (len(lignes) * lh) // 2 - 60
        for k, l in enumerate(lignes): reveal(img, l, font("s", s), y0 + k * lh, (lt - 0.2 - BEAT * k) / 0.6)
        yb = y0 + len(lignes) * lh + 60
        if sc.get("filet"): filet(img, yb, (lt - 1.0) / 0.6); yb += 50
        for k, l in enumerate(sc.get("sous", [])):
            reveal(img, l, font("n", 44, 500 if k == 0 else 400), yb + k * 70, (lt - 1.5 - 0.4 * k) / 0.6)
    elif ty == "pile":
        mots = sc["mots"]; s = fit_serif(mots, start=205); y0 = 900 - len(mots) * 100
        for k, m in enumerate(mots):
            st = 0.25 + 0.7 * k
            punch = 1 + 0.07 * math.exp(-(lt - st - 0.45) * 9) if lt > st + 0.45 else 1.0
            reveal(img, m, font("s", s), y0 + k * 200, (lt - st) / 0.55, scale=punch)
        if sc.get("pied"): reveal(img, sc["pied"], font("n", 40), 1400, (lt - 2.5) / 0.6)
    elif ty == "logo":
        if lt > 0.1:
            p = back((lt - 0.1) / 0.8); lw = int(820 * (0.75 + 0.25 * p)); lh = int(LOGO.height * lw / LOGO.width)
            L = LOGO.resize((lw, lh), Image.LANCZOS); L.putalpha(L.getchannel("A").point(lambda v: int(v * cl((lt - 0.1) / 0.4))))
            img.alpha_composite(L, ((W - lw) // 2, int(700 - lh / 2)))
        if sc.get("accroche"): reveal(img, sc["accroche"], font("n", 44), 950, (lt - 1.1) / 0.6, spacing=16)
        filet(img, 1180, (lt - 1.7) / 0.5, w=120, th=3)
        if sc.get("petit"): reveal(img, sc["petit"], font("n", 36), 1240, (lt - 2.0) / 0.6, spacing=14)
        if sc.get("grand"): reveal(img, sc["grand"], font("n", 96, 600), 1305, (lt - 2.4) / 0.6, spacing=20)
        if sc.get("note"): reveal(img, sc["note"], font("n", 38), 1470, (lt - 2.9) / 0.6)
    elif ty in NOUVELLES:
        NOUVELLES[ty](img, sc, lt)

# ---------- Formes supplémentaires (pour varier les Reels) ----------
TXT = (232, 228, 220)

def wrap(txt, f, maxw):
    """Coupe un texte en lignes ; les espaces insécables gardent les mots ensemble."""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10))); lignes, cur = [], ""
    for mot in txt.split(" "):
        essai = (cur + " " + mot).strip()
        if d.textlength(essai, font=f) <= maxw or not cur: cur = essai
        else: lignes.append(cur); cur = mot
    lignes.append(cur); return lignes

def gauche(img, txt, f, x, y, p, color=TXT):
    """Texte aligné à gauche qui glisse depuis la gauche en apparaissant."""
    if p <= 0: return
    a = int(255 * cl(p * 1.4)); dx = int((1 - eo(p)) * -60)
    ImageDraw.Draw(img).text((x + dx, y), txt, font=f, fill=color + (a,))

def s_compteur(img, sc, lt):
    """Grand chiffre qui défile jusqu'à sa valeur, puis son explication."""
    if sc.get("prefixe"): reveal(img, sc["prefixe"], font("n", 50, 500), 520, (lt - 0.1) / 0.5, color=TXT)
    if lt > 0:
        val = int(round(sc["valeur"] * eo((lt - 0.3) / 1.4)))
        txt = f"{val:,}".replace(",", " ") + sc.get("suffixe", "")
        f = font("s", 300); d = ImageDraw.Draw(img)
        d.text(((W - d.textlength(txt, font=f)) / 2, 600), txt, font=f, fill=GOLD + (int(255 * cl(lt / 0.3)),))
    filet(img, 1000, (lt - 1.6) / 0.5, w=160, th=3)
    for k, l in enumerate(sc.get("label", [])):
        reveal(img, l, font("n", 48, 500 if k == 0 else 400), 1050 + k * 70, (lt - 1.8 - 0.3 * k) / 0.6, color=TXT if k else GOLD)
    if sc.get("source"): reveal(img, sc["source"], font("n", 28), 1420, (lt - 2.6) / 0.6, color=DIM)

def s_liste(img, sc, lt):
    """Une seule scène : un titre, puis des cases cochées une à une."""
    ft = font("s", sc.get("taille", 96)); fi = font("n", 46)
    lt_titre = wrap(sc["titre"], ft, 900)
    haut = len(lt_titre) * ft.size * 1.02 + 90 + sum(len(wrap(x, fi, 760)) * 60 + 54 for x in sc["items"])
    y = int(max(330, 900 - haut / 2))
    for k, l in enumerate(lt_titre):
        reveal(img, l, ft, y, (lt - 0.1 - 0.3 * k) / 0.6); y += int(ft.size * 1.02)
    y += 90; d = ImageDraw.Draw(img)
    for i, item in enumerate(sc["items"]):
        st = 0.9 + sc.get("rythme", 0.8) * i; p = (lt - st) / 0.5
        lignes = wrap(item, fi, 760)
        if p > 0:
            a = int(255 * cl(p * 1.5)); c = 46
            d.rectangle([110, y + 8, 110 + c, y + 8 + c], outline=GOLD + (a,), width=4)
            q = eo((lt - st - 0.35) / 0.35)
            if q > 0:  # coche tracée en deux segments
                x0, y0 = 120, y + 32; x1, y1 = 131, y + 44; x2, y2 = 150, y + 18
                k1 = cl(q * 2); d.line([(x0, y0), (x0 + (x1 - x0) * k1, y0 + (y1 - y0) * k1)], fill=GOLD + (255,), width=6)
                if q > .5:
                    k2 = cl(q * 2 - 1); d.line([(x1, y1), (x1 + (x2 - x1) * k2, y1 + (y2 - y1) * k2)], fill=GOLD + (255,), width=6)
        for k, l in enumerate(lignes):
            gauche(img, l, fi, 196, y + k * 60, p)
        y += len(lignes) * 60 + 54

def s_machine(img, sc, lt):
    """Question tapée à la machine (curseur clignotant), puis la réponse."""
    f = font("s", sc.get("taille", 104)); lignes = wrap(sc["texte"], f, 880); fr = font("n", 50)
    haut = 120 + len(lignes) * f.size * 1.08 + 70 + len(wrap(sc.get("reponse", ""), fr, 880)) * 68
    y0 = int(max(330, 900 - haut / 2))
    if sc.get("surtitre"): reveal(img, sc["surtitre"], font("n", 34), y0, lt / 0.5, spacing=12)
    n = int(max(0, lt - 0.5) * sc.get("cps", 22)); d = ImageDraw.Draw(img); y = y0 + 120; reste = n; fin = (110, y)
    for l in lignes:
        part = l[:max(0, reste)]; reste -= len(l) + 1
        if part:
            d.text((100, y), part, font=f, fill=GOLD + (255,)); fin = (100 + d.textlength(part, font=f), y)
        y += int(f.size * 1.08)
    total = sum(len(l) + 1 for l in lignes); fini = 0.5 + total / sc.get("cps", 22)
    if lt < fini + 1.2 and int(lt * 2.4) % 2 == 0:
        d.rectangle([fin[0] + 8, fin[1] + 18, fin[0] + 14, fin[1] + f.size], fill=GOLD + (255,))
    y += 70
    for k, l in enumerate(wrap(sc.get("reponse", ""), fr, 880)):
        gauche(img, l, fr, 100, y + k * 68, (lt - fini - 0.3 - 0.2 * k) / 0.5)

def s_mythe(img, sc, lt):
    """Idée reçue barrée d'un trait or, puis la réalité."""
    fm = font("n", 56); lm = wrap(sc["mythe"], fm, 860); fr = font("s", sc.get("taille", 92)); lr = wrap(sc["realite"], fr, 900)
    haut = 80 + len(lm) * 74 + 100 + 80 + len(lr) * fr.size * 1.04
    y0 = int(max(330, 900 - haut / 2))
    reveal(img, sc.get("label_mythe", "IDÉE REÇUE"), font("n", 34), y0, lt / 0.5, spacing=12, color=DIM)
    d = ImageDraw.Draw(img); y = y0 + 80
    barre = eo((lt - 1.4) / 0.6)
    for k, l in enumerate(lm):
        a = int(255 * cl((lt - 0.3) / 0.5) * (1 - 0.45 * barre)); w = d.textlength(l, font=fm); x = (W - w) / 2
        d.text((x, y), l, font=fm, fill=TXT + (a,))
        bk = cl(barre * len(lm) - k)
        if bk > 0: d.line([(x - 10, y + 38), (x - 10 + (w + 20) * bk, y + 38)], fill=GOLD + (255,), width=6)
        y += 74
    y += 100
    reveal(img, sc.get("label_realite", "EN RÉALITÉ"), font("n", 34), y, (lt - 2.2) / 0.5, spacing=12); y += 80
    for k, l in enumerate(lr):
        reveal(img, l, fr, y, (lt - 2.6 - 0.3 * k) / 0.6); y += int(fr.size * 1.04)

NOUVELLES = {"compteur": s_compteur, "liste": s_liste, "machine": s_machine, "mythe": s_mythe}

# ---------- Pictos tracés (icônes au trait, dessinées progressivement) ----------
def _cercle(cx, cy, r, n=28):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]

def _epingle(cx, cy, r=26):
    """Épingle de carte (goutte), pointe en (cx, cy)."""
    yc = cy - 2.2 * r
    arc = [(cx + r * math.cos(math.radians(t)), yc + r * math.sin(math.radians(t))) for t in range(130, 411, 14)]
    return [(cx, cy)] + arc + [(cx, cy)]

# Chaque icône : liste de traits (polylignes) dans une boîte 400 x 400 ; (trait, pointillé)
PICTOS = {
    "camion": [
        ([(40, 130), (250, 130), (250, 280), (40, 280), (40, 130)], False),
        ([(40, 130), (61, 150), (82, 130), (103, 150), (124, 130), (145, 150), (166, 130), (187, 150), (208, 130), (229, 150), (250, 130)], False),
        ([(250, 175), (335, 175), (370, 225), (370, 280), (250, 280)], False),
        ([(268, 192), (326, 192), (348, 222), (268, 222), (268, 192)], False),
        ([(90, 195), (90, 240), (200, 240), (200, 195)], False),
        (_cercle(110, 290, 30), False), (_cercle(310, 290, 30), False),
        ([(0, 330), (400, 330)], True),
    ],
    "carte": [
        ([(40, 90), (150, 50), (250, 90), (360, 50), (360, 320), (250, 360), (150, 320), (40, 360), (40, 90)], False),
        ([(150, 50), (150, 320)], False), ([(250, 90), (250, 360)], False),
        ([(85, 300), (120, 250), (175, 235), (215, 190), (270, 175), (300, 130)], True),
        (_cercle(85, 300, 10, 14), False), (_cercle(215, 190, 10, 14), False),
        (_epingle(300, 130, 22), False),
    ],
    "village": [
        ([(10, 310), (390, 310)], False),
        ([(30, 310), (30, 215), (90, 165), (150, 215), (150, 310)], False),
        ([(75, 310), (75, 265), (105, 265), (105, 310)], False),
        ([(170, 310), (170, 175), (220, 135), (270, 175), (270, 310)], False),
        ([(220, 135), (220, 70)], False), ([(203, 92), (237, 92)], False),
        ([(205, 310), (205, 250), (220, 235), (235, 250), (235, 310)], False),
        ([(290, 310), (290, 230), (335, 195), (380, 230), (380, 310)], False),
        ([(318, 250), (352, 250), (352, 280), (318, 280), (318, 250)], False),
    ],
    "route": [
        ([(40, 380), (180, 120)], False), ([(360, 380), (220, 120)], False),
        ([(200, 380), (200, 125)], True),
        ([(0, 120), (130, 120)], False), ([(270, 120), (400, 120)], False),
        (_epingle(200, 100, 26), False),
    ],
    "immeuble": [
        ([(20, 370), (380, 370)], False),
        ([(90, 370), (90, 60), (310, 60), (310, 370)], False),
        ([(125, 95), (165, 95), (165, 135), (125, 135), (125, 95)], False), ([(235, 95), (275, 95), (275, 135), (235, 135), (235, 95)], False),
        ([(125, 165), (165, 165), (165, 205), (125, 205), (125, 165)], False), ([(235, 165), (275, 165), (275, 205), (235, 205), (235, 165)], False),
        ([(90, 250), (310, 250)], False),
        ([(110, 370), (110, 280), (170, 280), (170, 370)], False),
        ([(225, 300), (285, 300), (285, 345), (225, 345), (225, 300)], False),
        (_cercle(140, 325, 9, 12), False),
    ],
    "feuille": [
        ([(200, 360), (200, 290)], False),
        ([(200, 290), (130, 250), (95, 180), (110, 90), (200, 40), (290, 90), (305, 180), (270, 250), (200, 290)], False),
        ([(200, 290), (200, 70)], False),
        ([(200, 140), (150, 100)], False), ([(200, 140), (250, 100)], False),
        ([(200, 200), (140, 160)], False), ([(200, 200), (260, 160)], False),
        ([(60, 360), (340, 360)], True),
    ],
    "document": [
        ([(90, 40), (250, 40), (310, 100), (310, 360), (90, 360), (90, 40)], False),
        ([(250, 40), (250, 100), (310, 100)], False),
        ([(130, 140), (270, 140)], False), ([(130, 185), (270, 185)], False), ([(130, 230), (220, 230)], False),
        (_cercle(250, 295, 38, 24), False),
        ([(232, 296), (246, 310), (270, 282)], False),
    ],
    "recyclage": [
        ([(227.0, 72.8), (239.1, 76.0), (250.8, 80.3), (262.0, 85.8), (272.7, 92.2), (282.7, 99.7), (291.9, 108.1), (300.3, 117.3), (307.8, 127.3), (314.2, 138.0), (319.7, 149.2), (324.0, 160.9), (327.2, 173.0), (329.2, 185.3), (330.0, 197.7), (329.6, 210.2), (328.0, 222.6)], False),
        ([(354.5, 198.8), (328.0, 222.6), (311.2, 191.2)], False),
        ([(296.6, 287.0), (287.8, 295.8), (278.2, 303.8), (267.9, 310.8), (257.0, 316.8), (245.5, 321.8), (233.6, 325.6), (221.5, 328.2), (209.1, 329.7), (196.6, 330.0), (184.2, 329.0), (171.9, 326.9), (159.8, 323.6), (148.2, 319.2), (137.0, 313.7), (126.4, 307.1), (116.4, 299.6)], False),
        ([(123.7, 334.5), (116.4, 299.6), (152.0, 300.7)], False),
        ([(76.4, 240.2), (73.1, 228.1), (71.0, 215.8), (70.0, 203.4), (70.3, 190.9), (71.8, 178.5), (74.4, 166.4), (78.2, 154.5), (83.2, 143.0), (89.2, 132.1), (96.2, 121.8), (104.2, 112.2), (113.0, 103.4), (122.7, 95.5), (133.0, 88.6), (144.0, 82.7), (155.5, 77.8)], False),
        ([(121.7, 66.7), (155.5, 77.8), (136.7, 108.0)], False),
    ],
    "pave": [
        ([(40, 120), (360, 120), (360, 340), (40, 340), (40, 120)], False),
        ([(40, 193), (360, 193)], False), ([(40, 266), (360, 266)], False),
        ([(147, 120), (147, 193)], False), ([(253, 120), (253, 193)], False),
        ([(93, 193), (93, 266)], False), ([(200, 193), (200, 266)], False), ([(307, 193), (307, 266)], False),
        ([(147, 266), (147, 340)], False), ([(253, 266), (253, 340)], False),
        ([(20, 380), (380, 380)], True),
    ],
    "flocon": [
        ([(200.0, 200.0), (200.0, 40.0)], False),
        ([(165.0, 120.0), (200.0, 90.0), (235.0, 120.0)], False),
        ([(172.0, 75.0), (200.0, 52.0), (228.0, 75.0)], False),
        ([(200.0, 200.0), (338.5640646055102, 120.00000000000001)], False),
        ([(251.7820323027551, 129.68911086754466), (295.2627944162883, 145.0), (286.7820323027551, 190.31088913245534)], False),
        ([(294.25317547305485, 113.25128869403571), (328.17175976009696, 126.00000000000001), (322.25317547305485, 161.7487113059643)], False),
        ([(200.0, 200.0), (338.5640646055102, 280.0)], False),
        ([(286.7820323027551, 209.68911086754466), (295.2627944162883, 255.0), (251.7820323027551, 270.3108891324554)], False),
        ([(322.25317547305485, 238.2512886940357), (328.17175976009696, 274.0), (294.25317547305485, 286.74871130596426)], False),
        ([(200.0, 200.0), (200.0, 360.0)], False),
        ([(235.0, 280.0), (200.0, 310.0), (165.0, 280.0)], False),
        ([(228.0, 325.0), (200.0, 348.0), (172.0, 325.0)], False),
        ([(200.0, 200.0), (61.4359353944898, 280.0)], False),
        ([(148.2179676972449, 270.3108891324554), (104.73720558371174, 255.0), (113.21796769724489, 209.68911086754466)], False),
        ([(105.74682452694516, 286.74871130596426), (71.82824023990307, 274.0), (77.74682452694516, 238.2512886940357)], False),
        ([(200.0, 200.0), (61.43593539448983, 119.99999999999999)], False),
        ([(113.21796769724492, 190.31088913245534), (104.73720558371176, 145.0), (148.21796769724492, 129.68911086754466)], False),
        ([(77.74682452694518, 161.7487113059643), (71.8282402399031, 125.99999999999999), (105.74682452694518, 113.25128869403572)], False),
    ],
    "cintre": [
        ([(200, 120), (200, 95)], False),
        ([(200, 95), (186, 82), (184, 64), (194, 50), (210, 48), (222, 58), (224, 72)], False),
        ([(200, 120), (40, 250), (360, 250), (200, 120)], False),
        ([(60, 300), (340, 300)], True),
    ],
    "boutique": [
        ([(40, 360), (360, 360)], False),
        ([(60, 360), (60, 170), (340, 170), (340, 360)], False),
        ([(40, 170), (70, 90), (330, 90), (360, 170)], False),
        ([(40, 170), (40, 195), (93, 195), (93, 170)], False), ([(93, 195), (146, 195), (146, 170)], False),
        ([(146, 195), (200, 195), (200, 170)], False), ([(200, 195), (253, 195), (253, 170)], False),
        ([(253, 195), (306, 195), (306, 170)], False), ([(306, 195), (360, 195), (360, 170)], False),
        ([(95, 360), (95, 250), (165, 250), (165, 360)], False),
        ([(215, 250), (305, 250), (305, 310), (215, 310), (215, 250)], False),
    ],
    "sac": [
        ([(90, 140), (310, 140), (340, 360), (60, 360), (90, 140)], False),
        ([(150, 140), (150, 100), (170, 70), (200, 62), (230, 70), (250, 100), (250, 140)], False),
        ([(150, 190), (150, 205)], False), ([(250, 190), (250, 205)], False),
    ],
    "boite": [
        ([(70, 170), (330, 170), (330, 360), (70, 360), (70, 170)], False),
        ([(50, 120), (350, 120), (350, 170), (50, 170), (50, 120)], False),
        ([(200, 120), (200, 360)], False),
        ([(200, 120), (160, 70), (130, 80), (150, 115), (200, 120)], False),
        ([(200, 120), (240, 70), (270, 80), (250, 115), (200, 120)], False),
    ],
    "tablette": [
        ([(80, 60), (320, 60), (320, 360), (80, 360), (80, 60)], False),
        ([(200, 60), (200, 360)], False),
        ([(80, 135), (320, 135)], False), ([(80, 210), (320, 210)], False), ([(80, 285), (320, 285)], False),
    ],
    "laveuse": [
        ([(80, 40), (320, 40), (320, 370), (80, 370), (80, 40)], False),
        ([(80, 110), (320, 110)], False),
        ([(132.0, 75.0), (130.8, 80.2), (127.5, 84.4), (122.7, 86.7), (117.3, 86.7), (112.5, 84.4), (109.2, 80.2), (108.0, 75.0), (109.2, 69.8), (112.5, 65.6), (117.3, 63.3), (122.7, 63.3), (127.5, 65.6), (130.8, 69.8), (132.0, 75.0)], False), ([(220, 75), (290, 75)], False),
        ([(295.0, 240.0), (292.6, 261.1), (285.6, 281.2), (274.3, 299.2), (259.2, 314.3), (241.2, 325.6), (221.1, 332.6), (200.0, 335.0), (178.9, 332.6), (158.8, 325.6), (140.8, 314.3), (125.7, 299.2), (114.4, 281.2), (107.4, 261.1), (105.0, 240.0), (107.4, 218.9), (114.4, 198.8), (125.7, 180.8), (140.8, 165.7), (158.8, 154.4), (178.9, 147.4), (200.0, 145.0), (221.1, 147.4), (241.2, 154.4), (259.2, 165.7), (274.3, 180.8), (285.6, 198.8), (292.6, 218.9), (295.0, 240.0)], False), ([(262.0, 240.0), (260.4, 253.8), (255.9, 266.9), (248.5, 278.7), (238.7, 288.5), (226.9, 295.9), (213.8, 300.4), (200.0, 302.0), (186.2, 300.4), (173.1, 295.9), (161.3, 288.5), (151.5, 278.7), (144.1, 266.9), (139.6, 253.8), (138.0, 240.0), (139.6, 226.2), (144.1, 213.1), (151.5, 201.3), (161.3, 191.5), (173.1, 184.1), (186.2, 179.6), (200.0, 178.0), (213.8, 179.6), (226.9, 184.1), (238.7, 191.5), (248.5, 201.3), (255.9, 213.1), (260.4, 226.2), (262.0, 240.0)], False),
        ([(160, 255), (180, 238), (200, 255), (220, 238), (240, 255)], False),
    ],
    "tasse": [
        ([(90, 150), (290, 150), (270, 340), (110, 340), (90, 150)], False),
        ([(290, 190), (330, 190), (340, 215), (330, 255), (280, 270)], False),
        ([(60, 370), (340, 370)], False),
        ([(150, 120), (140, 95), (155, 70), (145, 45)], False), ([(200, 120), (190, 95), (205, 70), (195, 45)], False),
        ([(250, 120), (240, 95), (255, 70), (245, 45)], False),
    ],
}

def trace(img, nom, p, cx, cy, taille=440, dx=0, ep=9):
    """Dessine l'icône jusqu'à la fraction p de sa longueur (rendu 2x pour lisser)."""
    if p <= 0: return
    k = 2 * taille / 400; can = Image.new("RGBA", (2 * taille + 40, 2 * taille + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(can)
    traits = PICTOS[nom]
    longs = [sum(math.dist(a, b) for a, b in zip(t, t[1:])) for t, _ in traits]
    reste = p * sum(longs)
    for (pts, pointille), L in zip(traits, longs):
        if reste <= 0: break
        fait = 0.0
        for a, b in zip(pts, pts[1:]):
            seg = math.dist(a, b)
            if reste <= 0: break
            u = min(1, reste / seg) if seg else 1
            q = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            A = (20 + a[0] * k, 20 + a[1] * k); Q = (20 + q[0] * k, 20 + q[1] * k)
            if pointille:  # tirets de 24 px
                n = max(1, int(seg * u / 24))
                for j in range(0, n, 2):
                    t0, t1 = j / n, min(1, (j + 1) / n)
                    d.line([(A[0] + (Q[0] - A[0]) * t0, A[1] + (Q[1] - A[1]) * t0), (A[0] + (Q[0] - A[0]) * t1, A[1] + (Q[1] - A[1]) * t1)], fill=GOLD + (255,), width=2 * ep)
            else:
                d.line([A, Q], fill=GOLD + (255,), width=2 * ep, joint="curve")
                d.ellipse([Q[0] - ep, Q[1] - ep, Q[0] + ep, Q[1] + ep], fill=GOLD + (255,))
            reste -= seg; fait += seg
    sm = can.resize((can.width // 2, can.height // 2), Image.LANCZOS)
    img.alpha_composite(sm, (int(cx - sm.width / 2 + dx), int(cy - sm.height / 2)))

def s_picto(img, sc, lt):
    """Icône tracée (le camion arrive en roulant), puis surtitre, titre serif et texte court."""
    y = 330
    if sc.get("surtitre"): reveal(img, sc["surtitre"], font("n", 34), y, lt / 0.5, spacing=12)
    dx = 0
    if sc["icone"] == "camion": dx = int((1 - eo((lt - 0.1) / 1.3)) * -900)
    trace(img, sc["icone"], 1.0 if sc["icone"] == "camion" and lt > 0.1 else eio((lt - 0.2) / 1.5), W / 2, 700, dx=dx)
    ft = font("s", sc.get("taille", 104)); y = 1010
    for k, l in enumerate(wrap(sc.get("titre", ""), ft, 920)):
        reveal(img, l, ft, y, (lt - 1.1 - 0.3 * k) / 0.6); y += int(ft.size * 1.04)
    y += 30; fx = font("n", 50)
    for k, l in enumerate(wrap(sc.get("texte", ""), fx, 900)):
        reveal(img, l, fx, y, (lt - 1.7 - 0.3 * k) / 0.6, color=TXT); y += 70

NOUVELLES["picto"] = s_picto

# ---------- Style « conversation » (Reel problématique) : messages qui s'affichent comme sur un téléphone ----------
GRIS_BULLE = (58, 53, 54)
def _bulle(img, txt, droite, y, p, maxw=700):
    """Bulle de message ; droite=True : message envoyé (or), sinon reçu (gris). Renvoie la hauteur."""
    f = font("n", 46, 500); lignes = wrap(txt, f, maxw - 60); lh = 60
    d0 = ImageDraw.Draw(Image.new("RGB", (5, 5))); w = int(max(d0.textlength(l, font=f) for l in lignes)) + 60; h = len(lignes) * lh + 36
    if p <= 0: return h
    a = cl(p / 0.25); dy = int((1 - eo(p / 0.35)) * 40)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fond_ = GOLD if droite else GRIS_BULLE; coul = BG if droite else TXT
    d.rounded_rectangle([0, 0, w - 1, h - 1], 34, fill=fond_ + (255,))
    for k, l in enumerate(lignes): d.text((30, 18 + k * lh), l, font=f, fill=coul + (255,))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    x = W - 90 - w if droite else 90
    img.alpha_composite(lay, (x, y + dy)); return h
def _points(img, y, lt):
    """Indicateur « en train d'écrire » (trois points)."""
    lay = Image.new("RGBA", (170, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, 169, 79], 34, fill=GRIS_BULLE + (255,))
    for k in range(3):
        on = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(lt * 9 - k * 0.9))
        d.ellipse([38 + k * 36 - 10, 30, 38 + k * 36 + 10, 50], fill=TXT + (int(255 * on),))
    img.alpha_composite(lay, (90, y))
def s_messages(img, sc, lt):
    """En-tête de contact puis bulles une à une ; « eux » est précédé de « … en train d'écrire »."""
    d = ImageDraw.Draw(img)
    if sc.get("surtitre"): reveal(img, sc["surtitre"], font("n", 34), 300, lt / 0.5, spacing=12)
    # en-tête façon messagerie
    hp = cl(lt / 0.4)
    if hp > 0:
        d.ellipse([90, 390, 160, 460], fill=GRIS_BULLE + (int(255 * hp),))
        ini = sc.get("contact", "?")[0].upper(); fi = font("n", 36, 700)
        d.text((125 - d.textlength(ini, font=fi) / 2, 403), ini, font=fi, fill=GOLD + (int(255 * hp),))
        d.text((180, 395), sc.get("contact", ""), font=font("n", 40, 600), fill=TXT + (int(255 * hp),))
        d.text((180, 440), sc.get("statut", "en ligne"), font=font("n", 28), fill=DIM + (int(255 * hp),))
        d.line([(90, 490), (W - 90, 490)], fill=DIM + (int(120 * hp),), width=2)
    # les bulles sont dessinées sur un calque qui défile vers le haut quand il dépasse la zone (530 à 1470 px)
    cal = Image.new("RGBA", (W, 4000), (0, 0, 0, 0)); y = 0; t = 0.6; bas = 0
    for m in sc["messages"]:
        t = m.get("t", t); eux = m.get("de", "eux") == "eux"
        if eux and t - 0.9 <= lt < t: _points(cal, y, lt); bas = y + 80; break
        h = _bulle(cal, m["texte"], not eux, y, lt - t)
        if lt < t: break
        bas = y + h; y += h + 26; t += m.get("pause", 1.4 + 0.035 * len(m["texte"]))
    zone = 940; dec = max(0, bas - zone)
    img.alpha_composite(cal.crop((0, dec, W, dec + zone)), (0, 530))
NOUVELLES["messages"] = s_messages

def transition(img, kind, u):
    """Transitions variées : volet (or diagonal), fondu, glisse (panneau vertical), cercle, coupe (sèche)."""
    d = ImageDraw.Draw(img)
    if kind == "volet":
        x = int(-W * 1.3 + eio(u) * W * 2.6); sk = 260
        d.polygon([(x, 0), (x + W + sk, 0), (x + W, H), (x - sk, H)], fill=GOLD)
        d.polygon([(x + W + sk, 0), (x + W + sk + 90, 0), (x + W + 90, H), (x + W, H)], fill=BG)
    elif kind == "fondu":
        img.alpha_composite(Image.new("RGBA", (W, H), BG + (int(255 * (1 - abs(2 * u - 1))),)))
    elif kind == "glisse":
        top = int(H - eio(u) * 2 * H)
        d.rectangle([0, top, W, top + H], fill=BG)
        d.rectangle([0, top, W, top + 6], fill=GOLD); d.rectangle([0, top + H - 6, W, top + H], fill=GOLD)
    elif kind == "cercle":
        R = int(math.hypot(W, H) / 2) + 10; cx, cy = W // 2, H // 2
        m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
        r = int(R * eio(cl(u * 2))); dm.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        if u > .5:
            h = int(R * eio(cl(u * 2 - 1))); dm.ellipse([cx - h, cy - h, cx + h, cy + h], fill=0)
        img.paste(Image.new("RGBA", (W, H), GOLD + (255,)), (0, 0), m)
    # "coupe" : rien, coupure franche


def main(scenes_path, out):
    scenes = json.load(open(scenes_path))
    starts, t = [], 0.0
    for sc in scenes: starts.append(t); t += float(sc.get("duree", 4.0))
    T = t; cuts = starts[1:]
    tmp = tempfile.mkdtemp()
    for i in range(int(T * FPS)):
        t = i / FPS; img = Image.new("RGBA", (W, H), BG + (255,)); fond(img, t)
        n = sum(t >= c for c in cuts); lt = t - starts[n]
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        # Accroche lisible dès la 1re image : la 1re scène démarre avec une avance (1 s par défaut, clé "avance")
        # et une question tapée s'écrit vite (60 caractères/s) ; voir ROUTINE.md, section 3 ter
        if n == 0:
            sc0 = dict(scenes[0]); sc0.setdefault("cps", 60); scene(layer, sc0, lt + float(sc0.get("avance", 1.0)))
        else:
            scene(layer, scenes[n], lt)
        if scenes[n]["type"] != "logo": pied(layer, t)
        img.alpha_composite(layer)
        for k, c in enumerate(cuts, 1):
            u = (t - (c - 0.3)) / 0.6
            if 0 <= u <= 1: transition(img, scenes[k].get("transition", "volet"), u)
        if t > T - 0.6: img.alpha_composite(Image.new("RGBA", (W, H), BG + (int(255 * cl((t - (T - 0.6)) / 0.6)),)))
        img.convert("RGB").save(f"{tmp}/{i:04d}.png")
    wav = os.path.join(tmp, "musique.wav")
    subprocess.run([sys.executable, os.path.join(HERE, "musique.py"), str(T), json.dumps(cuts), wav], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%04d.png", "-i", wav,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print(f"OK : {out} ({T:.1f} s) — images dans {tmp}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
