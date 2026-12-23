"""Add a faint perturbation that disrupts how Stable Diffusion's encoder reads a photo."""
import argparse, math, random
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from diffusers import AutoencoderKL
from PIL import Image, ImageOps

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
TILE = 512
_vae = None

def vae():
    global _vae
    if _vae is None:
        _vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse").to(DEVICE).eval()
        _vae.requires_grad_(False)
    return _vae

def encode(x):
    return vae().encode(x * 2 - 1).latent_dist.mean

def distort(x):
    """Random resize and noise, so protection is more likely to survive re-saving."""
    if random.random() < 0.5:
        s = int(TILE * random.uniform(0.7, 1.0))
        x = F.interpolate(x, s, mode="bilinear", antialias=True)
        x = F.interpolate(x, TILE, mode="bilinear")
    return (x + torch.randn_like(x) * 0.01).clamp(0, 1)

def protect(img, strength=8, steps=200, progress=None):
    img = ImageOps.exif_transpose(img).convert("RGB")
    w, h = img.size
    x = torch.from_numpy(np.array(img)).permute(2, 0, 1)[None].float().div(255).to(DEVICE)
    x = F.pad(x, (0, max(0, TILE - w), 0, max(0, TILE - h)), mode="replicate")
    H, W = x.shape[-2:]
    eps = strength / 255
    step = eps / 10
    delta = torch.zeros_like(x)
    with torch.no_grad():
        target = encode(torch.full((1, 3, TILE, TILE), 0.5, device=DEVICE))
    tiles = [(t, l) for t in sorted({*range(0, H - TILE, TILE), H - TILE})
                    for l in sorted({*range(0, W - TILE, TILE), W - TILE})]
    total = steps * len(tiles)
    for i in range(total):
        t, l = tiles[i % len(tiles)]
        area = (..., slice(t, t + TILE), slice(l, l + TILE))
        d = delta[area].clone().requires_grad_(True)
        loss = F.mse_loss(encode(distort((x[area] + d).clamp(0, 1))), target)
        grad, = torch.autograd.grad(loss, d)
        delta[area] = (d.detach() - step * grad.sign()).clamp(-eps, eps)
        delta[area] = (x[area] + delta[area]).clamp(0, 1) - x[area]
        if progress:
            progress((i + 1) / total)
    out = (x + delta)[0, :, :h, :w].permute(1, 2, 0).mul(255).round()
    return Image.fromarray(out.byte().cpu().numpy())

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="image file or folder")
    p.add_argument("-o", "--out", default="protected")
    p.add_argument("--strength", type=int, default=8, help="max pixel change, 1-32")
    p.add_argument("--steps", type=int, default=200)
    a = p.parse_args()
    src = Path(a.input)
    files = [src] if src.is_file() else sorted(
        f for f in src.iterdir() if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in files:
        protect(Image.open(f), a.strength, a.steps).save(out / f"{f.stem}_protected.png")
        print("Protected", f.name)

if __name__ == "__main__":
    main()
