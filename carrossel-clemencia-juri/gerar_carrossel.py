from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
import numpy as np, os, sys

UP = "/root/.claude/uploads/1f883b76-be36-50bf-a705-d2154bf0eb3d/"
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, int(os.environ.get("ALTURA", 1350))
STORY = H > 1500
TOP = 230 if STORY else 64      # área segura do topo nos Stories
BOT = 230 if STORY else 0       # área segura da base nos Stories
NAVY = (6, 30, 68)
GOLD = (222, 184, 108)
WHITE = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SANS_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F = lambda p, s: ImageFont.truetype(p, s)

# ---------- logo (versão branca + dourado para fundo escuro) ----------
_l = Image.open(UP + "4bc9be38-image.png").convert("RGBA")
logo = Image.new("RGBA", _l.size, (255, 255, 255, 255)); logo.alpha_composite(_l); logo = logo.convert("RGB")
a = np.asarray(logo).astype(np.float32)
mn = a.min(axis=2)
alpha = np.clip((255 - mn) * 1.7, 0, 255)
gold_mask = (a[..., 0] > a[..., 2] + 45) & (a[..., 0] > 150)
rgb = np.empty_like(a)
rgb[:] = 255
rgb[gold_mask] = a[gold_mask]
logo_w = Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8), "RGBA")
logo_w = logo_w.crop(logo_w.getbbox())
mono = logo_w.crop((0, 0, logo_w.width, int(logo_w.height * 0.50)))
mono = mono.crop(mono.getbbox())


def enhance(img):
    img = ImageOps.exif_transpose(img).convert("RGB")
    img = ImageOps.autocontrast(img, cutoff=0.4)
    img = ImageEnhance.Contrast(img).enhance(1.07)
    img = ImageEnhance.Color(img).enhance(1.06)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    return img


def cover(img, fx=0.5, fy=0.5, zoom=1.0):
    r = max(W / img.width, H / img.height) * zoom
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x = int(np.clip(fx * img.width - W / 2, 0, img.width - W))
    y = int(np.clip(fy * img.height - H / 2, 0, img.height - H))
    return img.crop((x, y, x + W, y + H))


def gradient(base, start, end_alpha=238, top=True):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = np.zeros((H, W, 4), np.uint8)
    px[..., :3] = NAVY
    ys = np.arange(H)
    start = start + (H - 1350) - BOT
    t = np.clip((ys - start) / (H - start), 0, 1) ** 0.85
    al = (t * end_alpha)
    if top:  # leve escurecimento no topo para tag e logo
        al = np.maximum(al, np.clip((TOP + 220 - ys) / 220, 0, 1) ** 1.4 * 165)
    px[..., 3] = al[:, None].astype(np.uint8)
    ov = Image.fromarray(px, "RGBA")
    # vinheta suave
    vy, vx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((vx - W / 2) / (W / 2)) ** 2 + ((vy - H / 2) / (H / 2)) ** 2)
    vg = np.zeros((H, W, 4), np.uint8)
    vg[..., 3] = (np.clip(d - 0.75, 0, 1) * 110).astype(np.uint8)
    base = base.convert("RGBA")
    base.alpha_composite(Image.fromarray(vg, "RGBA"))
    base.alpha_composite(ov)
    return base


def wrap(draw, text, font, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=font) <= maxw:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def spaced(draw, xy, text, font, fill, sp=4):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + sp
    return x


def dots(draw, idx, total):
    r, gap = 6, 22
    x0 = W / 2 - (total - 1) * gap / 2
    for i in range(total):
        c = GOLD if i == idx else (255, 255, 255, 110)
        rr = r if i == idx else 4
        draw.ellipse((x0 + i * gap - rr, H - 52 - BOT - rr, x0 + i * gap + rr, H - 52 - BOT + rr), fill=c)


M = 72  # margem lateral
TOTAL = 8


def slide(n, photo, fx, fy, tag, title, body, ref, zoom=1.0, gstart=520):
    img = cover(enhance(Image.open(UP + photo)), fx, fy, zoom)
    img = gradient(img, gstart)
    d = ImageDraw.Draw(img)
    # topo: etapa + monograma
    spaced(d, (M, TOP), tag, F(SANS_B, 24), GOLD, 5)
    lg = mono.copy(); lg.thumbnail((200, 74), Image.LANCZOS)
    img.alpha_composite(lg, (W - M - lg.width, TOP - 14))
    # bloco inferior (de baixo para cima)
    ft, fb, fr = F(SERIF_B, 70), F(SANS, 33), F(SANS_M, 24)
    maxw = W - 2 * M
    tl = wrap(d, title, ft, maxw)
    bl = wrap(d, body, fb, maxw)
    rl = wrap(d, ref, fr, maxw - 28) if ref else []
    h_t, h_b, h_r = 78, 46, 34
    total_h = len(tl) * h_t + 30 + 26 + len(bl) * h_b + (30 + len(rl) * h_r if rl else 0)
    y = H - 100 - BOT - total_h
    for l in tl:
        d.text((M, y), l, font=ft, fill=WHITE); y += h_t
    y += 18
    d.rectangle((M, y, M + 90, y + 4), fill=GOLD); y += 38
    for l in bl:
        d.text((M, y), l, font=fb, fill=(240, 243, 248)); y += h_b
    if rl:
        y += 26
        d.rectangle((M, y + 4, M + 4, y + len(rl) * h_r - 6), fill=GOLD)
        for l in rl:
            d.text((M + 22, y), l, font=fr, fill=GOLD); y += h_r
    dots(d, n - 1, TOTAL)
    if n < TOTAL:
        d.text((W - M, H - 52 - BOT), "arraste  →", font=F(SANS_M, 22), fill=(255, 255, 255, 190), anchor="rm")
    img.convert("RGB").save(f"{OUT}/{n:02d}.jpg", quality=94, subsampling=0)



NOVAS = "/root/.claude/uploads/1f883b76-be36-50bf-a705-d2154bf0eb3d/"
CONTATO = ["Pablo Kellermann", "Advocacia Especializada", "Contato: (85) 98552-9186", "@pablo.kellermann"]


def cover_slide():
    img = cover(enhance(Image.open(NOVAS + "b74f8fad-image.jpg")), 0.42, 0.47)
    img = gradient(img, 520, 245, top=True)
    d = ImageDraw.Draw(img)
    lg = logo_w.copy(); lg.thumbnail((330, 210), Image.LANCZOS)
    img.alpha_composite(lg, (M, TOP - 4))
    y = H - 540 - BOT
    spaced(d, (M, y), "TRIBUNAL DO JÚRI  ·  DIREITO PENAL", F(SANS_B, 24), GOLD, 5); y += 56
    for l in ["Absolvição", "por Clemência"]:
        d.text((M, y), l, font=F(SERIF_B, 96), fill=WHITE); y += 98
    y += 22
    d.rectangle((M, y, M + 90, y + 4), fill=GOLD); y += 34
    for l in wrap(d, "Os jurados podem absolver mesmo reconhecendo o crime e a autoria? Entenda.", F(SERIF_I, 40), W - 2 * M - 60):
        d.text((M, y), l, font=F(SERIF_I, 40), fill=(240, 243, 248)); y += 50
    dots(d, 0, TOTAL)
    d.text((W - M, H - 52 - BOT), "arraste  →", font=F(SANS_M, 22), fill=(255, 255, 255, 190), anchor="rm")
    img.convert("RGB").save(f"{OUT}/01.jpg", quality=94, subsampling=0)


def final_slide():
    img = cover(enhance(Image.open(NOVAS + "eb00cdd9-image.jpg")), 0.45, 0.30)
    img = gradient(img, 640, 252, top=True)
    d = ImageDraw.Draw(img)
    lg = logo_w.copy(); lg.thumbnail((300, 190), Image.LANCZOS)
    img.alpha_composite(lg, (int(W / 2 - lg.width / 2), TOP - 10))
    y = H - 400 - BOT
    d.rectangle((W / 2 - 45, y, W / 2 + 45, y + 4), fill=GOLD); y += 34
    d.text((W / 2, y), "Fale com um advogado criminalista", font=F(SANS_M, 30), fill=(240, 243, 248), anchor="ma"); y += 60
    d.text((W / 2, y), "(85) 98552-9186", font=F(SERIF_B, 76), fill=WHITE, anchor="ma"); y += 96
    d.text((W / 2, y), "@pablo.kellermann", font=F(SANS_B, 38), fill=GOLD, anchor="ma"); y += 58
    d.text((W / 2, y), "Pablo Kellermann  ·  Advocacia Especializada", font=F(SANS, 24), fill=(200, 210, 225), anchor="ma")
    dots(d, TOTAL - 1, TOTAL)
    img.convert("RGB").save(f"{OUT}/{TOTAL:02d}.jpg", quality=94, subsampling=0)


cover_slide()
slide(2, "74deca96-image.jpg", 0.55, 0.30, "01 · O QUE É",
      "O que é a clemência?",
      "É a absolvição decidida pelos jurados mesmo quando reconhecem que o crime existiu e que o acusado foi o autor. Razões humanas, como piedade ou o contexto do fato, podem levar ao perdão.",
      "Decisão por íntima convicção, sem necessidade de fundamentação")
slide(3, "a59164ec-image.jpg", 0.42, 0.33, "02 · ONDE ESTÁ NA LEI",
      "O quesito genérico",
      "Depois de reconhecidas a materialidade e a autoria, a lei obriga a formular aos jurados a pergunta: \"O jurado absolve o acusado?\"",
      "Art. 483, III e § 2º, CPP")
slide(4, "24f710a4-image.jpg", 0.55, 0.33, "03 · COMO SE VOTA",
      "Ordem dos quesitos",
      "1. Materialidade do fato.\n2. Autoria ou participação.\n3. O jurado absolve o acusado?\nBastam 4 dos 7 votos. A resposta \"sim\" ao 3º quesito absolve.",
      "Arts. 483 e 489, CPP — decisões por maioria de votos")
slide(5, "c02ee89d-image.jpg", 0.6, 0.33, "04 · FUNDAMENTO",
      "Por que é possível?",
      "A Constituição garante ao Júri a plenitude de defesa, o sigilo das votações e a soberania dos veredictos. O jurado julga por íntima convicção e não precisa explicar o voto.",
      "Art. 5º, XXXVIII, \"a\", \"b\" e \"c\", CF")
slide(6, "8ab014a2-image.jpg", 0.55, 0.42, "05 · PAPEL DA DEFESA",
      "A tese em plenário",
      "A plenitude de defesa permite levar aos jurados argumentos jurídicos e também humanos e sociais. A clemência pode ser pedida ao lado das teses técnicas, com ética e lastro nas provas dos autos.",
      "Plenitude de defesa — art. 5º, XXXVIII, \"a\", CF")
slide(7, "4aeb2998-image.jpg", 0.4, 0.55, "06 · ATENÇÃO",
      "E se houver recurso?",
      "O cabimento de apelação do Ministério Público contra a absolvição pelo quesito genérico é tema debatido nos Tribunais. Cada caso exige análise técnica da defesa.",
      "Apelação — art. 593, III, \"d\", CPP",
      gstart=470)
final_slide()
print("ok")
