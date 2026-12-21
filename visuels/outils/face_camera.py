"""Reel « face caméra » Affaires Québec : une vidéo filmée (paysage) habillée en 9:16 aux couleurs AQ.

Mise en page (1080x1920) : fond noir #231F20 et arche en filigrane, titre serif or en haut,
vidéo pleine largeur au centre (filet or fin dessus et dessous), sous-titres DM Sans sous la vidéo
(mots entre *astérisques* en or), signature « A F F A I R E S  Q U É B E C », puis carte de fin (logo + appel à l'action).
La voix est celle de la personne filmée : aucune voix ajoutée.

Usage :
  python3 visuels/outils/face_camera.py montage.json sortie.mp4

montage.json :
{
  "source": "chemin/video.mp4",
  "garder": [[0.0, 15.8], [18.2, 59.0]],          # passages gardés (secondes de la source), dans l'ordre
  "titre": ["Notre méthode", "en 3 étapes"],
  "sous_titres": [[0.0, 2.4, "Dans un marché mondial *exigeant*,"], ...],   # temps de la SORTIE (après coupe)
  "chapitres": [[17.0, 21.0, "1 · CLARIFIER"]],     # optionnel : grand intertitre or au-dessus des sous-titres
  "fin": {"duree": 3.0, "lignes": ["Parle-nous de", "ton projet."], "action": "AFFAIRESQUEBEC.CA"}
}
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel
from reel import font, W, H

NOIR = (35, 31, 32); OR = (227, 167, 60); OR_ATT = (150, 120, 60); CLAIR = (232, 228, 220)
VY, VH = 600, 608  # position et hauteur de la vidéo (1080 x 608 pour du 16:9)


def mesure(t, f):
    return ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength(t, font=f)


def fond_fixe(titre):
    img = Image.new("RGBA", (W, H), NOIR + (255,)); reel.fond(img, 0.0); d = ImageDraw.Draw(img)
    s = 100
    while s > 60 and max(mesure(l, font("s", s)) for l in titre) > 940: s -= 4
    y = 200
    for l in titre:
        f = font("s", s); d.text(((W - mesure(l, f)) / 2, y), l, font=f, fill=OR); y += int(s * 1.02)
    d.rectangle([0, VY - 8, W, VY - 4], fill=OR); d.rectangle([0, VY + VH + 4, W, VY + VH + 8], fill=OR)
    d.line([(W / 2 - 440, 1700), (W / 2 + 440, 1700)], fill=OR_ATT, width=2)
    f = font("n", 34); txt = "AFFAIRES QUÉBEC"; ws = [mesure(c, f) for c in txt]; x = (W - sum(ws) - 14 * (len(txt) - 1)) / 2
    for c, w in zip(txt, ws): d.text((x, 1735), c, font=f, fill=OR); x += w + 14
    return img


def ligne_or(d, x, y, txt, f):
    """Écrit une ligne où les mots entre *…* sont en or."""
    for k, morceau in enumerate(txt.split("*")):
        if not morceau: continue
        d.text((x, y), morceau, font=f, fill=OR if k % 2 else CLAIR); x += mesure(morceau, f)


def sous_titre_png(txt, chemin):
    f = font("n", 56, 600); mots = txt.split(" "); lignes, cur = [], ""
    for m in mots:
        essai = (cur + " " + m).strip()
        if mesure(essai.replace("*", ""), f) > 960 and cur: lignes.append(cur); cur = m
        else: cur = essai
    lignes.append(cur)
    # garder l'or ouvert/fermé sur chaque ligne
    ouvert = False; propres = []
    for l in lignes:
        l2 = ("*" if ouvert else "") + l
        if l.count("*") % 2: ouvert = not ouvert
        if ouvert: l2 += "*"
        propres.append(l2)
    img = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(img); y = 10
    for l in propres:
        ligne_or(d, (W - mesure(l.replace("*", ""), f)) / 2, y, l, f); y += 76
    img.save(chemin)


def chapitre_png(txt, chemin):
    f = font("n", 52, 700); img = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    txt = txt.upper(); ws = [mesure(c, f) for c in txt]; x = (W - sum(ws) - 8 * (len(txt) - 1)) / 2
    for c, w in zip(txt, ws): d.text((x, 10), c, font=f, fill=OR); x += w + 8
    img.save(chemin)


def main(js, out):
    base = os.path.dirname(os.path.abspath(js)); m = json.load(open(js)); tmp = tempfile.mkdtemp()
    src = os.path.join(base, m["source"]) if not os.path.isabs(m["source"]) else m["source"]
    # 1. coupe et recolle les passages gardés
    parts = []
    for k, (a, b) in enumerate(m["garder"]):
        parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,scale=1080:{VH}:force_original_aspect_ratio=increase,crop=1080:{VH}[v{k}];"
                     f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={b - a - 0.06}:d=0.06[a{k}];")
    n = len(m["garder"])
    fc = "".join(parts) + "".join(f"[v{k}][a{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    coupe = f"{tmp}/coupe.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", coupe], check=True)
    T = sum(b - a for a, b in m["garder"])
    # 2. habillage : fond fixe + vidéo + sous-titres + chapitres
    fond_fixe(m["titre"]).convert("RGB").save(f"{tmp}/fond.png")
    entrees = ["-loop", "1", "-t", str(T), "-i", f"{tmp}/fond.png", "-i", coupe]
    fc = f"[0:v][1:v]overlay=0:{VY}[b0];"; cur = "b0"; idx = 2
    for k, (a, b, txt) in enumerate(m["sous_titres"]):
        p = f"{tmp}/st{k}.png"; sous_titre_png(txt, p); entrees += ["-i", p]
        fc += f"[{cur}][{idx}:v]overlay=0:{VY + VH + 60}:enable='between(t,{a},{b})'[b{idx}];"; cur = f"b{idx}"; idx += 1
    for k, (a, b, txt) in enumerate(m.get("chapitres", [])):
        p = f"{tmp}/ch{k}.png"; chapitre_png(txt, p); entrees += ["-i", p]
        fc += f"[{cur}][{idx}:v]overlay=0:{VY - 105}:enable='between(t,{a},{b})'[b{idx}];"; cur = f"b{idx}"; idx += 1
    fc += f"[{cur}]format=yuv420p[o]"
    corps = f"{tmp}/corps.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entrees, "-filter_complex", fc, "-map", "[o]", "-map", "1:a",
                    "-r", "30", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-t", str(T), corps], check=True)
    # 3. carte de fin (outil pub.py : logo, lignes, cadre d'action, musique)
    fin = m.get("fin")
    if fin:
        cj = f"{tmp}/fin.json"
        json.dump([{"duree": fin.get("duree", 3.0), "logo": True,
                    "lignes": [{"t": fin["lignes"][0], "taille": "m"}, {"t": fin["lignes"][1], "taille": "l", "cle": True, "delai": 0.2}],
                    "action": fin["action"], "t_action": 0.5, "note": fin.get("note", "")}], open(cj, "w"), ensure_ascii=False)
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "pub.py"), cj, f"{tmp}/fin.mp4"], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", corps, "-i", f"{tmp}/fin.mp4", "-filter_complex",
                        "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
                        "-c:v", "libx264", "-b:v", "2200k", "-maxrate", "2600k", "-bufsize", "4400k", "-preset", "slow",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", corps, "-c:v", "libx264", "-b:v", "2200k", "-maxrate", "2600k",
                        "-bufsize", "4400k", "-preset", "slow", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    print(f"OK : {out} — travail dans {tmp}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
