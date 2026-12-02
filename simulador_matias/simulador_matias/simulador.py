"""Simulador Matias Group - gera imagens de simulação prontas para WhatsApp (tema escuro)."""
import io
import json
import os
import platform
import subprocess
import tempfile
import time
from datetime import datetime
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
from PIL import Image

from imagem import ASSETS, EMPRESA, GRAD_NEON, gerar_imagem, gradiente, moeda

# ---------------------------------------------------------------- cores (tema escuro neon)
JANELA = "#0A0C1A"
TOPO = "#070914"
PAINEL = "#11152B"
CARTAO = "#1A1F3F"
CAMPO = "#161A36"
BORDA = "#2C3366"
LINHA = "#252C58"
TEXTO = "#EEF1FF"
MUDO = "#8F99C2"
CIANO = "#6EBEFF"
AZUL, AZUL_H = "#4C6FFF", "#3A58E0"
LARANJA, LARANJA_H = "#FF8A00", "#E07600"
CINZA_BTN, CINZA_BTN_H = "#232A55", "#2F3870"
PERIGO, PERIGO_BG, PERIGO_H = "#FF7A7A", "#2A1F3A", "#4A2540"

PADRAO = {
    "vendedores": [],
    "produtos": ["Novo Contrato"],
    "bancos": ["FACTA"],
    "especies": [
        "Aposentadoria por Idade",
        "Aposentadoria por Tempo de Contribuição",
        "Aposentadoria por Invalidez",
        "Pensão por Morte",
    ],
    "vendedor_ativo": "",
}


# ---------------------------------------------------------------- dados (ficam na pasta do usuário)
def pasta_dados() -> Path:
    if platform.system() == "Windows":
        base = Path(os.environ.get("APPDATA") or Path.home()) / "Simulador Matias Group"
    else:
        base = Path.home() / ".simulador_matias"
    base.mkdir(parents=True, exist_ok=True)
    return base


DADOS = pasta_dados() / "dados.json"


def carregar():
    try:
        d = json.loads(DADOS.read_text("utf-8")) if DADOS.exists() else {}
    except (OSError, ValueError):
        d = {}
    for k, v in PADRAO.items():
        d.setdefault(k, list(v) if isinstance(v, list) else v)
    return d


def salvar(d):
    try:
        DADOS.write_text(json.dumps(d, ensure_ascii=False, indent=2), "utf-8")
    except OSError:
        pass


def ler_valor(txt: str) -> float:
    t = txt.replace("R$", "").replace(" ", "").strip()
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    v = float(t)
    if v <= 0:
        raise ValueError
    return v


def mascara_moeda(entrada: ctk.CTkEntry):
    """Formata enquanto digita: 54375 -> 543,75"""
    txt = entrada.get()
    dig = "".join(c for c in txt if c.isdigit())[:11].lstrip("0")
    if not dig:
        if txt:
            entrada.delete(0, "end")
        return
    novo = f"{int(dig) / 100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if novo != txt:
        entrada.delete(0, "end")
        entrada.insert(0, novo)


# ---------------------------------------------------------------- componentes escuros
def campo(master, **kw):
    return ctk.CTkEntry(master, fg_color=CAMPO, border_color=BORDA, text_color=TEXTO,
                        placeholder_text_color=MUDO, **kw)


def combo(master, **kw):
    return ctk.CTkComboBox(master, fg_color=CAMPO, border_color=BORDA, button_color=BORDA,
                           button_hover_color="#3A4390", text_color=TEXTO, dropdown_fg_color=CARTAO,
                           dropdown_text_color=TEXTO, dropdown_hover_color=CINZA_BTN_H, **kw)


def aviso(janela, titulo, mensagem):
    """Janela de aviso no tema escuro (no lugar da caixa branca do Windows)."""
    top = ctk.CTkToplevel(janela)
    top.title(titulo)
    top.configure(fg_color=PAINEL)
    top.resizable(False, False)
    w, h = 440, 200
    x = janela.winfo_rootx() + (janela.winfo_width() - w) // 2
    y = janela.winfo_rooty() + (janela.winfo_height() - h) // 2
    top.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")
    top.transient(janela)
    ctk.CTkLabel(top, text=titulo, font=("Segoe UI", 17, "bold"), text_color=CIANO).pack(anchor="w", padx=28, pady=(24, 4))
    ctk.CTkLabel(top, text=mensagem, wraplength=380, justify="left", text_color=TEXTO).pack(anchor="w", padx=28)
    ctk.CTkButton(top, text="OK", width=110, height=36, fg_color=AZUL, hover_color=AZUL_H,
                  command=top.destroy).pack(side="bottom", anchor="e", padx=28, pady=20)
    top.after(150, lambda: (top.lift(), top.focus_force(), top.grab_set()))
    janela.wait_window(top)


# ---------------------------------------------------------------- área de transferência
def _copiar_windows(img) -> bool:
    """Copia a imagem (formatos DIB e PNG) sem depender de bibliotecas externas."""
    import ctypes

    bmp = io.BytesIO()
    img.convert("RGB").save(bmp, "BMP")
    dib = bmp.getvalue()[14:]
    png = io.BytesIO()
    img.save(png, "PNG")

    k32 = ctypes.WinDLL("kernel32")
    u32 = ctypes.WinDLL("user32")
    vp = ctypes.c_void_p
    k32.GlobalAlloc.argtypes, k32.GlobalAlloc.restype = [ctypes.c_uint, ctypes.c_size_t], vp
    k32.GlobalLock.argtypes, k32.GlobalLock.restype = [vp], vp
    k32.GlobalUnlock.argtypes = [vp]
    u32.OpenClipboard.argtypes = [vp]
    u32.SetClipboardData.argtypes, u32.SetClipboardData.restype = [ctypes.c_uint, vp], vp
    u32.RegisterClipboardFormatW.argtypes = [ctypes.c_wchar_p]

    def preparar(dados: bytes):
        h = k32.GlobalAlloc(0x0002, len(dados))          # GMEM_MOVEABLE
        p = k32.GlobalLock(h)
        ctypes.memmove(p, dados, len(dados))
        k32.GlobalUnlock(h)
        return h

    for _ in range(10):                                   # a área de transferência pode estar ocupada
        if u32.OpenClipboard(None):
            break
        time.sleep(0.1)
    else:
        return False
    try:
        u32.EmptyClipboard()
        u32.SetClipboardData(8, preparar(dib))            # CF_DIB
        u32.SetClipboardData(u32.RegisterClipboardFormatW("PNG"), preparar(png.getvalue()))
    finally:
        u32.CloseClipboard()
    return True


def copiar_imagem(img) -> bool:
    so = platform.system()
    try:
        if so == "Windows":
            try:
                if _copiar_windows(img):
                    return True
            except Exception:
                pass
            tmp = Path(tempfile.gettempdir()) / "simulacao_matias.png"
            img.save(tmp)
            ps = ("Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
                  f"[System.Windows.Forms.Clipboard]::SetImage([System.Drawing.Image]::FromFile('{tmp}'))")
            subprocess.run(["powershell", "-STA", "-NoProfile", "-Command", ps],
                           check=True, creationflags=0x08000000)
            return True
        tmp = Path(tempfile.gettempdir()) / "simulacao_matias.png"
        img.save(tmp)
        if so == "Darwin":
            subprocess.run(["osascript", "-e",
                            f'set the clipboard to (read (POSIX file "{tmp}") as «class PNGf»)'], check=True)
            return True
        subprocess.run(["xclip", "-selection", "clipboard", "-t", "image/png", "-i", str(tmp)], check=True)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------- lista editável (produtos / vendedores)
class ListaEditavel(ctk.CTkFrame):
    def __init__(self, master, titulo, ajuda, placeholder, chave, dados, ao_mudar):
        super().__init__(master, fg_color="transparent")
        self.chave, self.dados, self.ao_mudar = chave, dados, ao_mudar

        ctk.CTkLabel(self, text=titulo, font=("Segoe UI", 22, "bold"), text_color=CIANO).pack(anchor="w", padx=20, pady=(20, 0))
        ctk.CTkLabel(self, text=ajuda, text_color=MUDO).pack(anchor="w", padx=20, pady=(0, 14))

        linha = ctk.CTkFrame(self, fg_color="transparent")
        linha.pack(fill="x", padx=20)
        self.entrada = campo(linha, placeholder_text=placeholder, height=40, width=360)
        self.entrada.pack(side="left")
        self.entrada.bind("<Return>", lambda e: self.adicionar())
        ctk.CTkButton(linha, text="＋ Adicionar", height=40, fg_color=AZUL, hover_color=AZUL_H,
                      command=self.adicionar).pack(side="left", padx=10)

        self.area = ctk.CTkScrollableFrame(self, fg_color=JANELA, width=520,
                                           scrollbar_button_color=BORDA, scrollbar_button_hover_color="#3A4390")
        self.area.pack(fill="both", expand=True, padx=20, pady=16)
        self.desenhar()

    def adicionar(self):
        nome = self.entrada.get().strip()
        if not nome:
            return
        if nome.lower() in (x.lower() for x in self.dados[self.chave]):
            aviso(self.winfo_toplevel(), "Já cadastrado", f"“{nome}” já está na lista.")
            return
        self.dados[self.chave].append(nome)
        salvar(self.dados)
        self.entrada.delete(0, "end")
        self.desenhar()
        self.ao_mudar()

    def remover(self, nome):
        self.dados[self.chave].remove(nome)
        salvar(self.dados)
        self.desenhar()
        self.ao_mudar()

    def desenhar(self):
        for w in self.area.winfo_children():
            w.destroy()
        if not self.dados[self.chave]:
            ctk.CTkLabel(self.area, text="Nenhum item cadastrado ainda.", text_color=MUDO).pack(anchor="w", padx=8, pady=8)
        for nome in self.dados[self.chave]:
            r = ctk.CTkFrame(self.area, fg_color=CARTAO, corner_radius=10)
            r.pack(fill="x", pady=3)
            ctk.CTkLabel(r, text=nome, font=("Segoe UI", 14), text_color=TEXTO).pack(side="left", padx=14, pady=10)
            ctk.CTkButton(r, text="✕", width=34, height=30, fg_color=PERIGO_BG, text_color=PERIGO,
                          hover_color=PERIGO_H, command=lambda n=nome: self.remover(n)).pack(side="right", padx=8)


# ---------------------------------------------------------------- aplicação
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title(f"{EMPRESA} • Simulador de Consignado")
        self.geometry("1320x860")
        self.minsize(1150, 720)
        self.configure(fg_color=JANELA)
        self.after(250, self._icone)

        self.dados = carregar()
        self.sims = []
        self._timer = None

        topo = ctk.CTkFrame(self, fg_color=TOPO, corner_radius=0, height=68)
        topo.pack(fill="x")
        try:
            ico = Image.open(ASSETS / "icone.ico").convert("RGBA")
            self._ico = ctk.CTkImage(light_image=ico, dark_image=ico, size=(46, 46))
            ctk.CTkLabel(topo, text="", image=self._ico).pack(side="left", padx=(20, 12), pady=10)
        except Exception:
            pass
        ctk.CTkLabel(topo, text="MATIAS GROUP", font=("Segoe UI", 20, "bold"), text_color=TEXTO).pack(side="left")
        ctk.CTkLabel(topo, text="   Simulador de Empréstimo Consignado", text_color=MUDO,
                     font=("Segoe UI", 14)).pack(side="left")
        faixa = ctk.CTkFrame(self, height=3, fg_color=TOPO, corner_radius=0)
        faixa.pack(fill="x")
        self._faixa = ctk.CTkImage(light_image=gradiente((2600, 3), GRAD_NEON),
                                   dark_image=gradiente((2600, 3), GRAD_NEON), size=(2600, 3))
        ctk.CTkLabel(faixa, text="", image=self._faixa, height=3).place(x=0, y=0)

        abas = ctk.CTkTabview(self, fg_color=PAINEL, segmented_button_fg_color=TOPO,
                              segmented_button_selected_color=AZUL, segmented_button_selected_hover_color=AZUL_H,
                              segmented_button_unselected_color=CARTAO, segmented_button_unselected_hover_color=CINZA_BTN_H,
                              text_color=TEXTO)
        abas.pack(fill="both", expand=True, padx=16, pady=14)
        self.aba_sim = abas.add("  Simulação  ")
        aba_prod = abas.add("  Produtos  ")
        aba_vend = abas.add("  Vendedores  ")

        self._montar_simulacao()
        ListaEditavel(aba_prod, "Produtos", "Produtos que aparecem na etiqueta de cada simulação.",
                      "Ex.: Refinanciamento", "produtos", self.dados, self.atualizar_combos).pack(fill="both", expand=True)
        ListaEditavel(aba_vend, "Vendedores", "Equipe disponível para assinar as simulações.",
                      "Nome do vendedor(a)", "vendedores", self.dados, self.atualizar_combos).pack(fill="both", expand=True)

        self.atualizar_combos()
        self.desenhar_sims()
        self.atualizar_previa()

    def _icone(self):
        try:
            self.iconbitmap(str(ASSETS / "icone.ico"))
        except Exception:
            pass

    # ---------- aba de simulação
    def _montar_simulacao(self):
        esq = ctk.CTkScrollableFrame(self.aba_sim, fg_color="transparent", width=470,
                                     scrollbar_button_color=BORDA, scrollbar_button_hover_color="#3A4390")
        esq.pack(side="left", fill="y", padx=(6, 10), pady=6)
        dir_ = ctk.CTkFrame(self.aba_sim, fg_color=JANELA, corner_radius=14)
        dir_.pack(side="left", fill="both", expand=True, padx=(0, 6), pady=6)

        def rotulo(txt, mt=10):
            ctk.CTkLabel(esq, text=txt, font=("Segoe UI", 12, "bold"), text_color=MUDO).pack(anchor="w", pady=(mt, 2))

        rotulo("VENDEDOR(A)", 0)
        self.cb_vend = combo(esq, values=[""], state="readonly", height=38, command=self._trocou_vendedor)
        self.cb_vend.pack(fill="x")

        rotulo("NOME DO CLIENTE")
        self.e_cliente = campo(esq, height=38, placeholder_text="Nome completo")
        self.e_cliente.pack(fill="x")
        self.e_cliente.bind("<KeyRelease>", lambda e: self.agendar_previa())

        ctk.CTkFrame(esq, height=2, fg_color=LINHA).pack(fill="x", pady=16)
        ctk.CTkLabel(esq, text="Adicionar benefício", font=("Segoe UI", 17, "bold"), text_color=CIANO).pack(anchor="w")

        rotulo("PRODUTO")
        self.cb_prod = combo(esq, values=[""], state="readonly", height=38)
        self.cb_prod.pack(fill="x")
        rotulo("ESPÉCIE DO BENEFÍCIO")
        self.cb_esp = combo(esq, values=[""], height=38)
        self.cb_esp.pack(fill="x")
        rotulo("BANCO OFERTADO")
        self.cb_banco = combo(esq, values=[""], height=38)
        self.cb_banco.pack(fill="x")

        linha = ctk.CTkFrame(esq, fg_color="transparent")
        linha.pack(fill="x", pady=(10, 0))
        linha.columnconfigure((0, 1), weight=1, uniform="v")
        ctk.CTkLabel(linha, text="VALOR DA PARCELA", font=("Segoe UI", 12, "bold"), text_color=MUDO).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(linha, text="VALOR LIBERADO", font=("Segoe UI", 12, "bold"), text_color=MUDO).grid(row=0, column=1, sticky="w", padx=(8, 0))
        self.e_parcela = campo(linha, height=38, placeholder_text="543,75")
        self.e_parcela.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        self.e_liberado = campo(linha, height=38, placeholder_text="24.037,76")
        self.e_liberado.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(2, 0))
        for e in (self.e_parcela, self.e_liberado):
            e.bind("<KeyRelease>", lambda ev, w=e: mascara_moeda(w))
        self.e_liberado.bind("<Return>", lambda e: self.adicionar())

        ctk.CTkButton(esq, text="＋  Adicionar simulação", height=44, font=("Segoe UI", 15, "bold"),
                      fg_color=AZUL, hover_color=AZUL_H, command=self.adicionar).pack(fill="x", pady=(16, 6))

        ctk.CTkLabel(esq, text="Simulações deste cliente", font=("Segoe UI", 15, "bold"), text_color=CIANO).pack(anchor="w", pady=(14, 4))
        self.box_sims = ctk.CTkFrame(esq, fg_color="transparent")
        self.box_sims.pack(fill="x")
        self.lbl_totais = ctk.CTkLabel(esq, text="", justify="left", anchor="w", text_color="#FFB248", font=("Segoe UI", 13, "bold"))
        self.lbl_totais.pack(fill="x", pady=(8, 0))

        # prévia
        ctk.CTkLabel(dir_, text="Prévia da imagem", font=("Segoe UI", 15, "bold"), text_color=CIANO).pack(anchor="w", padx=18, pady=(14, 0))
        barra = ctk.CTkFrame(dir_, fg_color="transparent")
        barra.pack(side="bottom", fill="x", padx=14, pady=12)
        ctk.CTkButton(barra, text="📋  Copiar imagem", height=44, font=("Segoe UI", 14, "bold"), fg_color=AZUL,
                      hover_color=AZUL_H, command=self.copiar).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ctk.CTkButton(barra, text="💾  Salvar PNG", height=44, font=("Segoe UI", 14, "bold"), fg_color=LARANJA,
                      hover_color=LARANJA_H, text_color="#1A0E00", command=self.salvar_png).pack(side="left", expand=True, fill="x", padx=6)
        ctk.CTkButton(barra, text="Nova simulação", height=44, fg_color=CINZA_BTN, text_color=TEXTO,
                      hover_color=CINZA_BTN_H, command=self.nova).pack(side="left", padx=(6, 0))
        self.rolagem = ctk.CTkScrollableFrame(dir_, fg_color="transparent",
                                              scrollbar_button_color=BORDA, scrollbar_button_hover_color="#3A4390")
        self.rolagem.pack(fill="both", expand=True, padx=8, pady=6)
        self.lbl_previa = ctk.CTkLabel(self.rolagem, text="")
        self.lbl_previa.pack(pady=4)

    # ---------- estado / combos
    def atualizar_combos(self):
        d = self.dados
        vend = d["vendedores"] or ["(cadastre na aba Vendedores)"]
        self.cb_vend.configure(values=vend)
        ativo = d["vendedor_ativo"] if d["vendedor_ativo"] in d["vendedores"] else vend[0]
        self.cb_vend.set(ativo)
        if d["vendedores"] and d["vendedor_ativo"] != ativo:
            d["vendedor_ativo"] = ativo
            salvar(d)
        self.cb_prod.configure(values=d["produtos"] or [""])
        if self.cb_prod.get() not in d["produtos"]:
            self.cb_prod.set(d["produtos"][0] if d["produtos"] else "")
        self.cb_esp.configure(values=d["especies"])
        self.cb_banco.configure(values=d["bancos"])
        if not self.cb_banco.get():
            self.cb_banco.set(d["bancos"][0] if d["bancos"] else "")
        self.agendar_previa()

    def _trocou_vendedor(self, v):
        if v in self.dados["vendedores"]:
            self.dados["vendedor_ativo"] = v
            salvar(self.dados)
        self.agendar_previa()

    # ---------- simulações
    def adicionar(self):
        produto, especie, banco = self.cb_prod.get().strip(), self.cb_esp.get().strip(), self.cb_banco.get().strip()
        if not (produto and especie and banco):
            aviso(self, "Faltam dados", "Preencha produto, espécie do benefício e banco.")
            return
        try:
            parcela, liberado = ler_valor(self.e_parcela.get()), ler_valor(self.e_liberado.get())
        except ValueError:
            aviso(self, "Valor inválido", "Informe parcela e valor liberado em números (ex.: 543,75).")
            return
        self.sims.append({"produto": produto, "especie": especie, "banco": banco,
                          "parcela": parcela, "liberado": liberado})
        mudou = False
        for chave, val in (("especies", especie), ("bancos", banco)):
            if val.lower() not in (x.lower() for x in self.dados[chave]):
                self.dados[chave].append(val)
                mudou = True
        if mudou:
            salvar(self.dados)
            self.cb_esp.configure(values=self.dados["especies"])
            self.cb_banco.configure(values=self.dados["bancos"])
        self.e_parcela.delete(0, "end")
        self.e_liberado.delete(0, "end")
        self.cb_esp.set("")
        self.desenhar_sims()
        self.atualizar_previa()

    def remover(self, i):
        self.sims.pop(i)
        self.desenhar_sims()
        self.atualizar_previa()

    def desenhar_sims(self):
        for w in self.box_sims.winfo_children():
            w.destroy()
        if not self.sims:
            ctk.CTkLabel(self.box_sims, text="Nenhuma simulação adicionada ainda.", text_color=MUDO).pack(anchor="w")
        for i, s in enumerate(self.sims):
            r = ctk.CTkFrame(self.box_sims, fg_color=CARTAO, corner_radius=10)
            r.pack(fill="x", pady=3)
            ctk.CTkLabel(r, justify="left", anchor="w", wraplength=340, text_color=TEXTO,
                         text=f"{i + 1}. {s['especie']} • {s['banco']}\nParcela {moeda(s['parcela'])}  |  Liberado {moeda(s['liberado'])}"
                         ).pack(side="left", padx=10, pady=8)
            ctk.CTkButton(r, text="✕", width=32, height=30, fg_color=PERIGO_BG, text_color=PERIGO,
                          hover_color=PERIGO_H, command=lambda k=i: self.remover(k)).pack(side="right", padx=8)
        if len(self.sims) > 1:
            tp = sum(s["parcela"] for s in self.sims)
            tl = sum(s["liberado"] for s in self.sims)
            self.lbl_totais.configure(text=f"Soma das parcelas: {moeda(tp)}\nTotal liberado: {moeda(tl)}")
        else:
            self.lbl_totais.configure(text="")

    def nova(self):
        self.sims.clear()
        self.e_cliente.delete(0, "end")
        self.desenhar_sims()
        self.atualizar_previa()
        self.e_cliente.focus()

    # ---------- imagem
    def _vendedor(self):
        v = self.cb_vend.get()
        return v if v in self.dados["vendedores"] else ""

    def montar(self, validar=True):
        cliente = self.e_cliente.get().strip()
        if validar:
            if not self._vendedor():
                aviso(self, "Vendedor", "Cadastre e selecione um vendedor (aba Vendedores).")
                return None
            if not cliente:
                aviso(self, "Cliente", "Informe o nome do cliente.")
                return None
            if not self.sims:
                aviso(self, "Simulação", "Adicione ao menos uma simulação.")
                return None
        exemplo = [{"produto": "Novo Contrato", "especie": "Espécie do benefício", "banco": "Banco",
                    "parcela": 0.01, "liberado": 0.01}]
        return gerar_imagem(cliente or "Nome do cliente", self._vendedor() or "Nome do vendedor",
                            self.sims or exemplo)

    def agendar_previa(self):
        if self._timer:
            self.after_cancel(self._timer)
        self._timer = self.after(350, self.atualizar_previa)

    def atualizar_previa(self):
        img = self.montar(validar=False)
        w = 400
        h = int(img.height * w / img.width)
        self._ctkimg = ctk.CTkImage(light_image=img, dark_image=img, size=(w, h))
        self.lbl_previa.configure(image=self._ctkimg)

    def copiar(self):
        img = self.montar()
        if img is None:
            return
        if copiar_imagem(img):
            aviso(self, "Copiado", "Imagem copiada! Agora é só colar (Ctrl+V) no WhatsApp.")
        else:
            aviso(self, "Não foi possível copiar", "Use o botão “Salvar PNG” e envie o arquivo.")

    def salvar_png(self):
        img = self.montar()
        if img is None:
            return
        nome = "".join(c for c in self.e_cliente.get().strip() if c.isalnum() or c in " _-").strip().replace(" ", "_")
        padrao = f"Simulacao_{nome}_{datetime.now():%d-%m-%Y}.png"
        caminho = filedialog.asksaveasfilename(defaultextension=".png", initialfile=padrao,
                                               filetypes=[("Imagem PNG", "*.png")])
        if caminho:
            img.save(caminho)


if __name__ == "__main__":
    App().mainloop()
