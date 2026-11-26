# Gera versões da marca para fundo escuro: logo branco+dourado e monograma (marca d'água)
from PIL import Image
import numpy as np, sys
src, out = sys.argv[1], sys.argv[2]
_l = Image.open(src).convert("RGBA")
bg = Image.new("RGBA", _l.size, (255, 255, 255, 255)); bg.alpha_composite(_l)
a = np.asarray(bg.convert("RGB")).astype(np.float32)
alpha = np.clip((255 - a.min(axis=2)) * 1.7, 0, 255)
gold = (a[..., 0] > a[..., 2] + 45) & (a[..., 0] > 150)
rgb = np.full_like(a, 255); rgb[gold] = a[gold]
logo = Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8), "RGBA")
logo = logo.crop(logo.getbbox()); logo.save(f"{out}/logo-claro.png")
mono = logo.crop((0, 0, logo.width, int(logo.height * 0.50))); mono = mono.crop(mono.getbbox())
mono.save(f"{out}/monograma-claro.png")
# monograma totalmente dourado para selo/marca d'água
m = np.asarray(mono).copy(); m[..., :3] = (222, 184, 108)
Image.fromarray(m, "RGBA").save(f"{out}/monograma-dourado.png")
print(logo.size, mono.size)
