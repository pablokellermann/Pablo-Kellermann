"""Apresentação profissional em PDF (para envio rápido pelo WhatsApp).

Uso:  python3 gerar_apresentacao.py
Gera: apresentacao-pablo-kellermann.pdf (e as páginas em JPG na pasta paginas/)

Preencha o dicionário DADOS abaixo. Campos vazios ("") aparecem no PDF
como "[ preencher ]", para que nada seja publicado com informação inventada.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
import numpy as np, os

# ------------------------------------------------------------------ DADOS
DADOS = {
    "nome": "Pablo Kellermann",
    "titulo": "Advogado Criminalista",
    "oab": "",                      # ex.: "OAB/CE 00.000"
    "cidade": "",                   # ex.: "Fortaleza – CE"
    "anos_atuacao": "",             # ex.: "10+"
    "processos": "",                # ex.: "500+"
    "juris": "",                    # ex.: "80+"  (sessões plenárias realizadas)
    "formacao": "",                 # ex.: "Pós-graduado em Ciências Criminais"
    "escritorio_nome": "Pablo Kellermann · Advocacia Especializada",
    "endereco": "",                 # ex.: "Rua X, 123, sala 4 – Bairro, Cidade/CE"
    "atendimento": "",              # ex.: "Seg. a sex., 8h às 18h · Plantão 24h para prisões"
    "telefone": "(85) 98552-9186",
    "instagram": "@pablo.kellermann",
    "email": "",
}
# -------------------------------------------------------------------------

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
TJ = os.path.join(RAIZ, "carrossel-tribunal-do-juri", "stories")
CL = os.path.join(RAIZ, "carrossel-clemencia-juri", "stories")
OUT_DIR = os.path.join(AQUI, "paginas")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 1080, 1350
NAVY = (6, 30, 68)
NAVY_D = (3, 18, 44)
GOLD = (222, 184, 108)
WHITE = (255, 255, 255)
SOFT = (200, 210, 225)

SERIF_B = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SANS_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F = lambda p, s: ImageFont.truetype(p, s)


def v(chave):
    return DADOS.get(chave) or "[ preencher ]"


def foto(arq, caixa):
    """Recorta a área da foto (sem textos) das artes já produzidas."""
    return Image.open(arq).convert("RGB").crop(caixa)


def cover(img, w, h, fx=0.5, fy=0.5):
    r = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x = int(np.clip(fx * img.width - w / 2, 0, img.width - w))
    y = int(np.clip(fy * img.height - h / 2, 0, img.height - h))
    return img.crop((x, y, x + w, y + h))


def fundo_navy():
    yy, xx = np.mgrid[0:H, 0:W]
    t = np.clip((yy / H) * 0.8 + (xx / W) * 0.2, 0, 1)[..., None]
    a = np.array(NAVY, float) * (1 - t) + np.array(NAVY_D, float) * t
    return Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")


def degrade(img, ini, fim=255, topo=0):
    """Escurece a foto em azul-marinho de `ini` até o fim da página."""
    w, h = img.size
    ys = np.arange(h)
    al = np.clip((ys - ini) / max(1, (h - ini) * 0.55), 0, 1) ** 0.9 * fim
    if topo:
        al = np.maximum(al, np.clip((topo - ys) / topo, 0, 1) ** 1.5 * 170)
    px = np.zeros((h, w, 4), np.uint8)
    px[..., :3] = NAVY
    px[..., 3] = al[:, None].astype(np.uint8)
    img = img.convert("RGBA")
    img.alpha_composite(Image.fromarray(px, "RGBA"))
    return img


def wrap(d, txt, font, maxw):
    out = []
    for par in txt.split("\n"):
        linha = ""
        for p in par.split():
            t = (linha + " " + p).strip()
            if d.textlength(t, font=font) <= maxw:
                linha = t
            else:
                out.append(linha); linha = p
        out.append(linha)
    return out


def paragrafo(d, xy, txt, font, maxw, fill=WHITE, lh=1.45):
    x, y = xy
    for l in wrap(d, txt, font, maxw):
        d.text((x, y), l, font=font, fill=fill)
        y += int(font.size * lh)
    return y


def cabecalho(d, tag, n, total=6):
    d.text((72, 70), tag.upper(), font=F(SANS_B, 22), fill=GOLD)
    s = f"{n:02d} / {total:02d}"
    tw = d.textlength(s, font=F(SANS_M, 22))
    d.rounded_rectangle((W - 72 - tw - 16, 58, W - 56, 104), 23, fill=NAVY)
    d.text((W - 72, 70), s, font=F(SANS_M, 22), fill=SOFT, anchor="ra")


def monograma(d, cx, y, s=1.0, cor=WHITE):
    d.text((cx, y), "PK", font=F(SERIF_B, int(84 * s)), fill=cor, anchor="ma")
    d.line((cx - 60 * s, y + 104 * s, cx + 60 * s, y + 104 * s), fill=GOLD, width=max(2, int(3 * s)))


def rodape(d):
    d.line((72, H - 96, W - 72, H - 96), fill=(255, 255, 255, 60), width=1)
    d.text((72, H - 72), DADOS["nome"].upper() + "  ·  ADVOCACIA CRIMINAL",
           font=F(SANS_B, 18), fill=SOFT)
    d.text((W - 72, H - 72), DADOS["telefone"], font=F(SANS_B, 18), fill=GOLD, anchor="ra")


def titulo(d, xy, txt, tam=68):
    x, y = xy
    f = F(SERIF_B, tam)
    for l in txt.split("\n"):
        d.text((x, y), l, font=f, fill=WHITE)
        y += int(tam * 1.1)
    d.line((x, y + 14, x + 90, y + 14), fill=GOLD, width=4)
    return y + 50


# ------------------------------------------------------------------ páginas
def p1_capa():
    img = cover(foto(f"{TJ}/12.jpg", (0, 60, 1080, 1010)), W, H, 0.5, 0.35)
    img = ImageEnhance.Brightness(img).enhance(1.02)
    img = degrade(img, 640, 250, topo=330)
    d = ImageDraw.Draw(img)
    monograma(d, W / 2, 70, 0.9)
    d.text((W / 2, 190), "ADVOCACIA ESPECIALIZADA", font=F(SANS_B, 20), fill=GOLD, anchor="ma")
    y = 905
    d.text((W / 2, y), DADOS["nome"], font=F(SERIF_B, 96), fill=WHITE, anchor="ma"); y += 118
    d.text((W / 2, y), DADOS["titulo"].upper() + "  ·  TRIBUNAL DO JÚRI",
           font=F(SANS_B, 26), fill=GOLD, anchor="ma"); y += 58
    d.text((W / 2, y), f"{v('oab')}   ·   {v('cidade')}", font=F(SANS_M, 26), fill=SOFT, anchor="ma"); y += 70
    d.text((W / 2, y), "Defesa técnica do inquérito à sustentação oral no Tribunal.",
           font=F(SERIF_I, 32), fill=WHITE, anchor="ma")
    rodape(d)
    return img


def p2_sobre():
    img = fundo_navy()
    retrato = cover(foto(f"{CL}/08.jpg", (160, 400, 920, 1290)), 440, 560, 0.5, 0.4)
    retrato = ImageEnhance.Brightness(retrato).enhance(1.03)
    img.paste(retrato, (W - 72 - 440, 170))
    d = ImageDraw.Draw(img)
    d.rectangle((W - 72 - 440 - 14, 156, W - 72 + 14, 170 + 560 + 14), outline=GOLD, width=2)
    cabecalho(d, "Quem sou", 2)
    y = titulo(d, (72, 190), "Prazer,\nsou Pablo\nKellermann.", 70)
    f = F(SANS, 27)
    y = paragrafo(d, (72, y + 10), "Advogado criminalista com atuação concentrada no "
                  "Tribunal do Júri e na defesa em todas as fases da persecução penal.",
                  f, 470)
    y = 790
    for rot, val in (("Inscrição", v("oab")), ("Formação", v("formacao")),
                     ("Atuação desde", v("anos_atuacao") if not DADOS["anos_atuacao"] else DADOS["anos_atuacao"] + " anos de advocacia"),
                     ("Base", v("cidade"))):
        d.text((72, y), rot.upper(), font=F(SANS_B, 20), fill=GOLD)
        d.text((340, y - 6), val, font=F(SANS_M, 30), fill=WHITE)
        y += 74
        d.line((72, y - 22, W - 72, y - 22), fill=(40, 70, 115), width=1)
    d.text((72, y + 20), "“Cada fase do processo é uma oportunidade de defesa.”",
           font=F(SERIF_I, 34), fill=SOFT)
    rodape(d)
    return img


def p3_numeros():
    img = cover(foto(f"{TJ}/07.jpg", (0, 330, 960, 1250)), W, H, 0.55, 0.3)
    img = degrade(img, 330, 250, topo=260)
    d = ImageDraw.Draw(img)
    cabecalho(d, "Trajetória em números", 3)
    y = titulo(d, (72, 700), "Experiência que se\nconstrói na tribuna.", 64)
    cards = ((v("anos_atuacao"), "anos de\nadvocacia"),
             (v("processos"), "processos\npatrocinados"),
             (v("juris"), "sessões do\nTribunal do Júri"))
    cw, gap = 296, 24
    for i, (num, rot) in enumerate(cards):
        x = 72 + i * (cw + gap)
        d.rounded_rectangle((x, y, x + cw, y + 250), 18, fill=(6, 30, 68, 215), outline=GOLD, width=2)
        fn = F(SERIF_B, 76 if not num.startswith("[") else 34)
        d.text((x + cw / 2, y + 40 + (0 if not num.startswith("[") else 22)), num,
               font=fn, fill=GOLD, anchor="ma")
        yy = y + 150
        for l in rot.split("\n"):
            d.text((x + cw / 2, yy), l, font=F(SANS_M, 24), fill=WHITE, anchor="ma"); yy += 32
    rodape(d)
    return img


AREAS = [
    ("Tribunal do Júri", "Crimes dolosos contra a vida, da 1ª fase ao plenário."),
    ("Prisões e Habeas Corpus", "Audiência de custódia, liberdade provisória e revogação de preventiva."),
    ("Lei de Drogas", "Tráfico e uso (Lei 11.343/2006), desclassificação e nulidades."),
    ("Armas e Estatuto do Desarmamento", "Porte e posse (Lei 10.826/2003)."),
    ("Violência Doméstica", "Lei Maria da Penha (Lei 11.340/2006) e medidas protetivas."),
    ("Crime Organizado e Lavagem", "Leis 12.850/2013, 9.613/1998 e o novo marco legal."),
    ("Execução Penal", "Progressão de regime, livramento e benefícios (LEP)."),
    ("Recursos nos Tribunais", "Apelação, RESE e sustentação oral."),
]


def p4_areas():
    img = fundo_navy()
    d = ImageDraw.Draw(img)
    cabecalho(d, "Áreas de atuação", 4)
    y = titulo(d, (72, 150), "Onde posso ajudar", 64)
    cw, ch, gx, gy = 456, 196, 24, 22
    for i, (t, s) in enumerate(AREAS):
        x = 72 + (i % 2) * (cw + gx)
        yy = y + (i // 2) * (ch + gy)
        d.rounded_rectangle((x, yy, x + cw, yy + ch), 16, fill=(12, 42, 88), outline=(40, 72, 120), width=1)
        d.rectangle((x, yy + 26, x + 5, yy + 80), fill=GOLD)
        ty = yy + 26
        for l in wrap(d, t, F(SERIF_B, 32), cw - 60):
            d.text((x + 30, ty), l, font=F(SERIF_B, 32), fill=WHITE); ty += 38
        paragrafo(d, (x + 30, ty + 8), s, F(SANS, 21), cw - 60, fill=SOFT, lh=1.4)
    rodape(d)
    return img


ETAPAS = [
    ("Inquérito", "acompanhamento desde a delegacia"),
    ("Instrução", "resposta à acusação e audiência"),
    ("Plenário", "estratégia, debates e quesitos"),
    ("Tribunais", "recursos e sustentação oral no TJCE"),
]


def p5_atuacao():
    img = fundo_navy()
    a = cover(foto(f"{TJ}/05.jpg", (0, 320, 1080, 1180)), 528, 520, 0.55, 0.45)
    b = cover(foto(f"{TJ}/11.jpg", (0, 320, 1080, 1170)), 528, 520, 0.5, 0.45)
    img.paste(a, (0, 0)); img.paste(b, (552, 0))
    img = degrade(img, 300, 255, topo=300)
    d = ImageDraw.Draw(img)
    cabecalho(d, "Como atuo", 5)
    y = titulo(d, (72, 560), "Do inquérito ao Tribunal", 62)
    for i, (t, s) in enumerate(ETAPAS):
        yy = y + i * 118
        d.ellipse((72, yy, 136, yy + 64), outline=GOLD, width=3)
        d.text((104, yy + 32), str(i + 1), font=F(SERIF_B, 34), fill=GOLD, anchor="mm")
        d.text((166, yy + 2), t, font=F(SERIF_B, 36), fill=WHITE)
        d.text((166, yy + 46), s, font=F(SANS, 24), fill=SOFT)
        if i < len(ETAPAS) - 1:
            d.line((104, yy + 70, 104, yy + 112), fill=GOLD, width=2)
    rodape(d)
    return img


def p6_contato():
    img = cover(foto(f"{TJ}/01.jpg", (0, 450, 1080, 1090)), W, H, 0.4, 0.35)
    img = ImageEnhance.Brightness(img.filter(ImageFilter.GaussianBlur(3))).enhance(0.6)
    img = degrade(img, 120, 248, topo=200)
    d = ImageDraw.Draw(img)
    cabecalho(d, "Escritório e contato", 6)
    monograma(d, W / 2, 300, 1.1)
    d.text((W / 2, 450), DADOS["escritorio_nome"], font=F(SERIF_B, 40), fill=WHITE, anchor="ma")
    y = 560
    linhas = (("Endereço", v("endereco")), ("Atendimento", v("atendimento")),
              ("WhatsApp", DADOS["telefone"]), ("Instagram", DADOS["instagram"]),
              ("E-mail", v("email")))
    for rot, val in linhas:
        d.text((W / 2, y), rot.upper(), font=F(SANS_B, 20), fill=GOLD, anchor="ma")
        ls = wrap(d, val, F(SANS_M, 30), W - 220)
        yy = y + 34
        for l in ls:
            d.text((W / 2, yy), l, font=F(SANS_M, 30), fill=WHITE, anchor="ma"); yy += 40
        y = yy + 34
    d.text((W / 2, H - 190), "Atendimento com sigilo profissional.",
           font=F(SERIF_I, 32), fill=SOFT, anchor="ma")
    d.text((W / 2, H - 140), "Conteúdo informativo. Cada caso exige análise individual.",
           font=F(SANS, 18), fill=(150, 165, 190), anchor="ma")
    rodape(d)
    return img


if __name__ == "__main__":
    paginas = [p1_capa(), p2_sobre(), p3_numeros(), p4_areas(), p5_atuacao(), p6_contato()]
    rgb = [p.convert("RGB") for p in paginas]
    for i, p in enumerate(rgb, 1):
        p.save(os.path.join(OUT_DIR, f"{i:02d}.jpg"), quality=92)
    pdf = os.path.join(AQUI, "apresentacao-pablo-kellermann.pdf")
    rgb[0].save(pdf, save_all=True, append_images=rgb[1:], resolution=144, quality=88)
    print(pdf, os.path.getsize(pdf) // 1024, "KB")
