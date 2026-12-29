#!/usr/bin/env python3
"""Genere les icones PNG d'une appli outils maison de Julu (style pastel bleu).
Usage : python3 faire-icones.py <jeux-du-soir|listes-cadeaux|journal-du-matin|mes-applis> <dossier>"""
import io, math, os, sys
from PIL import Image, ImageDraw

S = 4


def degrade(size, haut, bas):
    img = Image.new("RGB", (size, size), haut)
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        d.line([(0, y), (size, y)], fill=tuple(int(haut[i] + (bas[i] - haut[i]) * t) for i in range(3)))
    return img


def masque(size, rayon):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=rayon, fill=255)
    return m


def etoile(d, x, y, r, couleur):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=couleur)


def jeux(d, cx, cy, u):
    d.ellipse([cx - 0.30 * u, cy - 0.30 * u, cx + 0.30 * u, cy + 0.30 * u], fill="#ffe9a8")
    d.ellipse([cx - 0.14 * u, cy - 0.34 * u, cx + 0.40 * u, cy + 0.20 * u], fill="#1c2a6e")
    for x, y, r in [(0.30, -0.26, 0.075), (0.10, 0.30, 0.055), (-0.32, 0.22, 0.045)]:
        etoile(d, cx + x * u, cy + y * u, r * u, "#d6e6ff")


def cadeaux(d, cx, cy, u):
    d.rounded_rectangle([cx - 0.34 * u, cy - 0.10 * u, cx + 0.34 * u, cy + 0.36 * u], radius=0.06 * u, fill="#ffffff")
    d.rounded_rectangle([cx - 0.40 * u, cy - 0.24 * u, cx + 0.40 * u, cy - 0.04 * u], radius=0.05 * u, fill="#ffffff")
    d.rectangle([cx - 0.07 * u, cy - 0.24 * u, cx + 0.07 * u, cy + 0.36 * u], fill="#3b82e0")
    d.ellipse([cx - 0.26 * u, cy - 0.48 * u, cx - 0.01 * u, cy - 0.22 * u], outline="#3b82e0", width=int(0.075 * u))
    d.ellipse([cx + 0.01 * u, cy - 0.48 * u, cx + 0.26 * u, cy - 0.22 * u], outline="#3b82e0", width=int(0.075 * u))
    d.ellipse([cx - 0.05 * u, cy - 0.30 * u, cx + 0.05 * u, cy - 0.20 * u], fill="#1e4f8a")


def journal(d, cx, cy, u):
    d.rounded_rectangle([cx - 0.30 * u, cy - 0.34 * u, cx + 0.30 * u, cy + 0.36 * u], radius=0.07 * u, fill="#ffffff")
    d.ellipse([cx - 0.14 * u, cy - 0.22 * u, cx + 0.14 * u, cy + 0.06 * u], fill="#ffd166")
    for y in [0.16, 0.25]:
        d.rounded_rectangle([cx - 0.18 * u, cy + y * u, cx + 0.18 * u, cy + (y + 0.045) * u], radius=0.022 * u, fill="#3b82e0")


def applis(d, cx, cy, u):
    g, t = 0.035, 0.27
    for ix, x in enumerate([-t - g / 2, g / 2]):
        for iy, y in enumerate([-t - g / 2, g / 2]):
            d.rounded_rectangle([cx + x * u, cy + y * u, cx + (x + t) * u, cy + (y + t) * u], radius=0.07 * u, fill="#ffffff")
            mx, my, r = cx + (x + t / 2) * u, cy + (y + t / 2) * u, 0.075 * u
            if (ix, iy) == (0, 0):
                d.ellipse([mx - r, my - r, mx + r, my + r], fill="#3b82e0")
            elif (ix, iy) == (1, 0):
                etoile(d, mx, my, r * 1.15, "#f59e0b")
            elif (ix, iy) == (0, 1):
                d.rounded_rectangle([mx - r, my - r, mx + r, my + r], radius=0.03 * u, fill="#22a06b")
            else:
                d.polygon([(mx, my - r), (mx + r, my), (mx, my + r), (mx - r, my)], fill="#e0607e")


SPECS = {
    "jeux-du-soir": ((36, 52, 130), (16, 20, 58), jeux),
    "listes-cadeaux": ((224, 239, 255), (150, 198, 248), cadeaux),
    "journal-du-matin": ((224, 242, 254), (147, 197, 253), journal),
    "mes-applis": ((224, 239, 255), (140, 190, 246), applis),
}


def rendre(spec, taille, maskable=False):
    haut, bas, dessin = spec
    grand = taille * S
    img = degrade(grand, haut, bas)
    dessin(ImageDraw.Draw(img), grand / 2, grand / 2, grand * (0.72 if maskable else 0.92))
    img = img.resize((taille, taille), Image.LANCZOS)
    if maskable:
        return img.convert("RGBA")
    out = Image.new("RGBA", (taille, taille), (0, 0, 0, 0))
    out.paste(img, (0, 0), masque(taille, int(taille * 0.22)))
    return out


def enregistrer(img, chemin):
    q = img.quantize(colors=64, method=Image.FASTOCTREE, dither=Image.NONE)
    buf = io.BytesIO()
    q.save(buf, "PNG", optimize=True)
    with open(chemin, "wb") as f:
        f.write(buf.getvalue())


def main():
    app, dossier = sys.argv[1], sys.argv[2]
    spec = SPECS[app]
    os.makedirs(dossier, exist_ok=True)
    enregistrer(rendre(spec, 192), os.path.join(dossier, "icon-192.png"))
    enregistrer(rendre(spec, 512), os.path.join(dossier, "icon-512.png"))
    enregistrer(rendre(spec, 512, True), os.path.join(dossier, "icon-maskable-512.png"))
    print("icones ok :", app)


if __name__ == "__main__":
    main()
