#!/usr/bin/env python3
"""Erzeugt die App-Icons aus dem Confetti-Dogs-Logo (logo-src.png).

Das Logo ist eine gefüllte weinrote Hunde-Silhouette mit Konfetti (#6d2239) auf
hellem Grund. Da es einfarbig ist, kommt es auf eine WEISSE Kachel (auf Beere wäre
es unsichtbar). Das Logo wird auf seinen Inhalt zugeschnitten und mittig platziert.

- apple-touch-icon.png (180) : weiße Kachel, Logo zentriert (iOS rundet selbst)
- icon-512.png (512)         : dasselbe in 512 (maskable, Logo im Sicherheitsbereich)
- logo.png (256)             : fürs App-Header-Rund (weißer Kreis)
"""
from PIL import Image

src = Image.open("logo-src.png").convert("RGBA")

# auf Weiß flachlegen und auf den Logo-Inhalt zuschneiden
flat = Image.alpha_composite(Image.new("RGBA", src.size, (255, 255, 255, 255)), src).convert("RGB")
mask = flat.convert("L").point(lambda v: 255 if v < 245 else 0)   # alles, was nicht ~weiß ist
bbox = mask.getbbox()
pad = int(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * 0.06)
crop = flat.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                  min(src.size[0], bbox[2] + pad), min(src.size[1], bbox[3] + pad)))


def tile(size, frac):
    canvas = Image.new("RGB", (size, size), (255, 255, 255))
    target = int(size * frac)
    cw, ch = crop.size
    sc = target / max(cw, ch)
    r = crop.resize((max(1, int(cw * sc)), max(1, int(ch * sc))), Image.LANCZOS)
    canvas.paste(r, ((size - r.size[0]) // 2, (size - r.size[1]) // 2))
    return canvas


tile(180, 0.84).save("apple-touch-icon.png")
tile(512, 0.80).save("icon-512.png")
tile(256, 0.90).save("logo.png")
print("OK -> apple-touch-icon.png, icon-512.png, logo.png | crop", crop.size)
