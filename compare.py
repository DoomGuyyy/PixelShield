"""python compare.py original.png edit.png protected_edit.png"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

if len(sys.argv) != 4:
    sys.exit(__doc__)

S, P, TOP = 480, 30, 110
W, H = 3 * S + 4 * P, TOP + S + 70
BG, GREEN, RED, CYAN = "#05090f", "#39ff88", "#ff4d6d", "#22d3ee"

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
for x in range(0, W, 40):
    d.line([(x, 0), (x, H)], fill="#0d1b24")
for y in range(0, H, 40):
    d.line([(0, y), (W, y)], fill="#0d1b24")

def text(x, y, s, size, color):
    d.text((x, y), s, font=ImageFont.load_default(size), fill=color, anchor="mm")

text(W / 2, 55, "PIXELSHIELD // by DoomGuyyy", 46, GREEN)
labels = [("ORIGINAL", CYAN), ("AI EDIT: UNPROTECTED", RED), ("AI EDIT: PROTECTED", GREEN)]
for i, (path, (label, color)) in enumerate(zip(sys.argv[1:], labels)):
    x = P + i * (S + P)
    d.rectangle([x - 4, TOP - 4, x + S + 3, TOP + S + 3], outline=color, width=3)
    img.paste(ImageOps.fit(Image.open(path).convert("RGB"), (S, S)), (x, TOP))
    text(x + S / 2, TOP + S + 35, label, 26, color)

os.makedirs("images", exist_ok=True)
img.save("images/comparison.png")
print("Saved images/comparison.png")
