"""Gerador da imagem de simulação - Matias Group (tema escuro neon)."""
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# Pasta dos recursos (funciona tanto no Python quanto dentro do executável)
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ASSETS = BASE / "assets"

EMPRESA = "Matias Group"
# Quando a empresa tiver CNPJ, troque a linha abaixo, por exemplo: "CNPJ 00.000.000/0001-00"
IDENTIFICACAO = "CPF do responsável: 090.931.293-17"

# ---------------------------------------------------------------- paleta da marca (neon)
BG = (10, 12, 26)
HEADER_BG = (7, 9, 22)
BAND = (14, 17, 36)
PANEL = (19, 23, 46)
PANEL_DEEP = (13, 16, 34)
WHITE = (246, 248, 255)
MUTED = (143, 153, 190)
CYAN = (110, 190, 255)
ORANGE = (255, 178, 72)
PILL = (33, 40, 80)
LINE = (58, 66, 120)

GRAD_NEON = [(0, (24, 144, 255)), (.5, (140, 64, 255)), (1, (255, 140, 10))]
GRAD_FILL = [(0, (30, 90, 255)), (.5, (118, 54, 236)), (1, (255, 118, 10))]
GRAD_TEXT = [(0, (96, 204, 255)), (.5, (204, 134, 255)), (1, (255, 178, 72))]
GRAD_SUM = [(0, (18, 28, 70)), (1, (52, 24, 66))]

W = 1080          # largura final (px)
SS = 2            # supersampling (suaviza bordas)
M = 48            # margem lateral


# ---------------------------------------------------------------- utilidades
def moeda(v: float) -> str:
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _font(size, bold=False):
    px = int(size * SS)
    for nome in ((ASSETS / "Poppins-Bold.ttf") if bold else (ASSETS / "Poppins-Regular.ttf"),
                 "arialbd.ttf" if bold else "arial.ttf",
                 "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(str(nome), px)
        except OSError:
            continue
    return ImageFont.load_default(px)


def gradiente(size, stops, vertical=False) -> Image.Image:
    w, h = max(1, int(size[0])), max(1, int(size[1]))
    n = h if vertical else w
    faixa = Image.new("RGB", (1, n) if vertical else (n, 1))
    px = faixa.load()
    for i in range(n):
        t = i / max(1, n - 1)
        cor = stops[-1][1]
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                u = (t - t0) / (t1 - t0) if t1 > t0 else 0
                cor = tuple(int(c0[k] + (c1[k] - c0[k]) * u) for k in range(3))
                break
        px[(0, i) if vertical else (i, 0)] = cor
    return faixa.resize((w, h))


_logo_cache = None


def _logo() -> Image.Image:
    """Logo em 'neon puro' (fundo preto): soma-se a qualquer fundo escuro."""
    global _logo_cache
    if _logo_cache is None:
        _logo_cache = Image.open(ASSETS / "logo_matias.png").convert("RGB")
    return _logo_cache


def logo_sobre(cor_fundo, altura) -> Image.Image:
    """Logo já aplicada sobre uma cor de fundo (usada na interface do app)."""
    lg = _logo()
    w = int(lg.width * altura / lg.height)
    lg = lg.resize((w, int(altura)), Image.LANCZOS)
    return ImageChops.add(Image.new("RGB", lg.size, cor_fundo), lg)


_header_cache = {}


def _cabecalho(altura) -> Image.Image:
    """Cabeçalho escuro com brilho neon azul/laranja e a logo (gerado uma vez só)."""
    if altura in _header_cache:
        return _header_cache[altura]
    w, h = W * SS, altura * SS
    base = Image.new("RGB", (w, h), HEADER_BG)
    brilho = Image.new("RGB", (w, h), (0, 0, 0))
    bd = ImageDraw.Draw(brilho)
    r = int(h * 0.75)
    bd.ellipse([-r // 2, h - r // 2, r + r // 2, h + r // 2 + r // 3], fill=(18, 84, 255))
    bd.ellipse([w - r - r // 2, h - r // 2, w + r // 2, h + r // 2 + r // 3], fill=(255, 112, 10))
    brilho = brilho.filter(ImageFilter.GaussianBlur(h // 4)).point(lambda v: int(v * 0.42))
    base = ImageChops.add(base, brilho)

    lh = (altura - 40) * SS
    lg = _logo()
    lw = int(lg.width * lh / lg.height)
    lg = lg.resize((lw, lh), Image.LANCZOS)
    x, y = (w - lw) // 2, (h - lh) // 2 - 4 * SS
    regiao = base.crop((x, y, x + lw, y + lh))
    base.paste(ImageChops.add(regiao, lg), (x, y))
    _header_cache[altura] = base
    return base


# ---------------------------------------------------------------- imagem
def gerar_imagem(cliente, vendedor, simulacoes, data=None) -> Image.Image:
    """simulacoes: lista de dicts {produto, especie, parcela, liberado, banco}"""
    data = data or datetime.now().strftime("%d/%m/%Y")
    n = len(simulacoes)
    total_parcelas = round(sum(s["parcela"] for s in simulacoes), 2)
    total_liberado = round(sum(s["liberado"] for s in simulacoes), 2)

    HEADER, BAND_H, INFO, CARD, GAP, SUM, FOOT = 380, 84, 236, 318, 28, 262, 176
    y_info = HEADER + BAND_H
    y_cards = y_info + INFO
    y_sum = y_cards + n * (CARD + GAP)
    H = y_sum + (SUM + GAP if n > 1 else 0) + FOOT

    S = lambda v: int(v * SS)
    img = Image.new("RGB", (S(W), S(H)), BG)
    d = ImageDraw.Draw(img)

    def texto(x, y, t, f, cor, anchor="la"):
        d.text((S(x), S(y)), t, font=f, fill=cor, anchor=anchor)

    def texto_neon(x, y, t, f, anchor="la"):
        box = d.textbbox((S(x), S(y)), t, font=f, anchor=anchor)
        w, h = box[2] - box[0], box[3] - box[1]
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).text((S(x) - box[0], S(y) - box[1]), t, font=f, fill=255, anchor=anchor)
        img.paste(gradiente((w, h), GRAD_TEXT), (box[0], box[1]), m)

    def ajustar(t, tam, larg, bold=True):
        while tam > 14:
            f = _font(tam, bold)
            if d.textlength(t, font=f) <= S(larg):
                return f
            tam -= 2
        return _font(tam, bold)

    def rr(x0, y0, x1, y1, raio, fill=None, outline=None, w=0):
        d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(raio),
                            fill=fill, outline=outline, width=S(w) if w else 0)

    def rr_grad(x0, y0, x1, y1, raio, stops):
        w, h = S(x1) - S(x0), S(y1) - S(y0)
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=S(raio), fill=255)
        img.paste(gradiente((w, h), stops), (S(x0), S(y0)), m)

    def faixa_neon(y, altura):
        img.paste(gradiente((S(W), S(altura)), GRAD_NEON), (0, S(y)))

    def painel(x0, y0, x1, y1, borda=3, miolo=PANEL):
        rr_grad(x0, y0, x1, y1, 24, GRAD_NEON)
        rr(x0 + borda, y0 + borda, x1 - borda, y1 - borda, 24 - borda, fill=miolo)

    # ---------- Cabeçalho
    img.paste(_cabecalho(HEADER), (0, 0))
    faixa_neon(HEADER - 5, 5)

    d.rectangle([0, S(HEADER), S(W), S(y_info)], fill=BAND)
    texto(W / 2, HEADER + BAND_H / 2, "SIMULAÇÃO DE EMPRÉSTIMO CONSIGNADO", _font(29, True), WHITE, "mm")

    # ---------- Cliente / Consultor
    x = M + 10
    texto(x, y_info + 30, "CLIENTE", _font(18, True), CYAN)
    texto(x, y_info + 56, cliente, ajustar(cliente, 44, W - 2 * x), WHITE)
    texto(x, y_info + 134, "CONSULTOR(A)", _font(18, True), CYAN)
    texto(x, y_info + 160, vendedor, ajustar(vendedor, 29, W - 2 * x, False), WHITE)

    # ---------- Cards de simulação
    for i, s in enumerate(simulacoes):
        y0 = y_cards + i * (CARD + GAP)
        x0, x1 = M, W - M
        y1 = y0 + CARD
        painel(x0, y0, x1, y1, borda=3)

        tl, ir = x0 + 36, x1 - 36

        prod = s["produto"].upper()
        fp = _font(16, True)
        pw = d.textlength(prod, font=fp) / SS + 36
        rr(tl, y0 + 26, tl + pw, y0 + 62, 18, fill=PILL)
        texto(tl + pw / 2, y0 + 45, prod, fp, CYAN, "mm")

        texto(tl, y0 + 84, "ESPÉCIE DO BENEFÍCIO", _font(15, True), MUTED)
        texto(tl, y0 + 106, s["especie"], ajustar(s["especie"], 28, 560), WHITE)
        texto(ir, y0 + 84, "BANCO", _font(15, True), MUTED, "ra")
        texto(ir, y0 + 106, s["banco"], ajustar(s["banco"], 28, 300), WHITE, "ra")

        by, bh = y0 + 168, 126
        bw = (ir - tl - 24) / 2
        rr(tl, by, tl + bw, by + bh, 18, fill=PANEL_DEEP, outline=LINE, w=2)
        texto(tl + 28, by + 22, "VALOR DA PARCELA", _font(16, True), CYAN)
        v = moeda(s["parcela"])
        texto(tl + 28, by + 52, v, ajustar(v, 48, bw - 56), WHITE)

        bx = tl + bw + 24
        rr_grad(bx, by, ir, by + bh, 18, GRAD_FILL)
        texto(bx + 28, by + 22, "VALOR LIBERADO", _font(16, True), (236, 232, 255))
        v = moeda(s["liberado"])
        texto(bx + 28, by + 52, v, ajustar(v, 48, bw - 56), (255, 255, 255))

    # ---------- Resumo (somente com mais de uma simulação)
    if n > 1:
        x0, x1 = M, W - M
        y0, y1 = y_sum, y_sum + SUM
        painel(x0, y0, x1, y1, borda=3, miolo=PANEL)
        rr_grad(x0 + 3, y0 + 3, x1 - 3, y1 - 3, 21, GRAD_SUM)

        tl, ir = x0 + 40, x1 - 40
        texto_neon(tl, y0 + 30, f"RESUMO • {n} SIMULAÇÕES", _font(19, True))
        d.line([S(tl), S(y0 + 74), S(ir), S(y0 + 74)], fill=LINE, width=SS)

        col = (ir - tl - 40) / 2
        texto(tl, y0 + 92, "SOMA DAS PARCELAS", _font(15, True), CYAN)
        v = moeda(total_parcelas)
        texto_neon(tl, y0 + 118, v, ajustar(v, 48, col))
        texto(tl, y0 + 196, "valor mensal total descontado", _font(15), MUTED)

        cx = tl + col + 40
        texto(cx, y0 + 92, "TOTAL LIBERADO AO CLIENTE", _font(15, True), CYAN)
        v = moeda(total_liberado)
        texto_neon(cx, y0 + 118, v, ajustar(v, 48, col))
        texto(cx, y0 + 196, "soma de todos os valores liberados", _font(15), MUTED)

    # ---------- Rodapé
    yf = H - FOOT
    d.rectangle([0, S(yf), S(W), S(H)], fill=(7, 8, 19))
    faixa_neon(yf, 5)
    texto(W / 2, yf + 54, f"Simulação realizada em {data}", _font(24, True), WHITE, "mm")
    texto(W / 2, yf + 96, f"{EMPRESA}  •  {IDENTIFICACAO}", _font(19, True), ORANGE, "mm")
    texto(W / 2, yf + 136, "Valores sujeitos à análise e aprovação de crédito.", _font(16), MUTED, "mm")

    return img.resize((W, H), Image.LANCZOS)


if __name__ == "__main__":
    demo = [
        {"produto": "Novo Contrato", "especie": "Aposentadoria por Idade",
         "parcela": 543.75, "liberado": 24037.76, "banco": "FACTA"},
        {"produto": "Novo Contrato", "especie": "Pensão por Morte",
         "parcela": 210.00, "liberado": 9350.10, "banco": "FACTA"},
    ]
    gerar_imagem("Maria das Graças Oliveira", "Nome do Vendedor", demo).save("teste.png")
    gerar_imagem("João Souza", "Nome do Vendedor", demo[:1]).save("teste_1.png")
