"""Recibo no modelo Fortes (2 vias por A4). Uso: importar e chamar gerar(dados, saida)."""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, black

W, H = A4
S = 72 / 70  # coordenadas medidas em px (70 dpi) -> pt
GREY = Color(0.78, 0.78, 0.78)


def fmt(v):
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def recibo(c, d, off):
    def Y(py):
        return H - (py + off) * S

    def box(x1, y1, x2, y2, fill=None):
        if fill:
            c.setFillColor(fill)
            c.rect(x1 * S, Y(y2), (x2 - x1) * S, (y2 - y1) * S, stroke=1, fill=1)
            c.setFillColor(black)
        else:
            c.rect(x1 * S, Y(y2), (x2 - x1) * S, (y2 - y1) * S)

    def lbl(x, y, t):
        c.setFont("Helvetica", 4.6); c.drawString(x * S + 1.5, Y(y) - 5.2, t)

    def val(x, y, t, size=7.2, right=None, center=None):
        c.setFont("Helvetica", size)
        if right is not None:
            c.drawRightString(right * S - 2, Y(y), t)
        elif center is not None:
            c.drawCentredString(center * S, Y(y), t)
        else:
            c.drawString(x * S + 1.5, Y(y), t)

    c.setLineWidth(0.5)
    # cabeçalho
    box(57, 28, 260, 50); box(260, 28, 537, 50)
    c.setFont("Helvetica-Bold", 10.5); c.drawCentredString(158 * S, Y(38.5), "Recibo de Pagamento")
    c.setFont("Helvetica", 7.2); c.drawCentredString(158 * S, Y(47), d["tipo"])
    lbl(260, 28, "Data e Assinatura")
    val(262, 45, "___/___/_____", 7)
    c.line(333 * S, Y(45), 532 * S, Y(45))
    # empregador
    box(57, 50, 260, 66); box(260, 50, 365, 66); box(365, 50, 412, 66); box(412, 50, 537, 66)
    lbl(57, 50, "Empregador"); val(57, 63, d["empregador"])
    lbl(260, 50, "Inscrição"); val(260, 63, d["cnpj"])
    lbl(365, 50, "Admissão"); val(365, 63, d["admissao"])
    lbl(412, 50, "Competência"); val(412, 63, d["competencia"])
    # empregado
    box(57, 66, 260, 87, GREY); box(260, 66, 392, 87); box(392, 66, 537, 87)
    lbl(57, 66, "Empregado"); val(57, 81, d["empregado"])
    lbl(260, 66, "Cargo"); val(260, 81, d.get("cargo", ""))
    lbl(392, 66, "Lotação"); val(392, 81, d.get("lotacao", ""))
    # cpf/banco
    for a, b in [(57, 160), (160, 235), (235, 355), (355, 437), (437, 537)]:
        box(a, 87, b, 104)
    lbl(57, 87, "CPF:"); val(57, 101, d.get("cpf", ""))
    c.setFont("Helvetica", 4.6)
    for cx, t in [(197, "Banco"), (295, "Agência"), (396, "Conta"), (487, "Tipo de Conta")]:
        c.drawCentredString(cx * S, Y(87) - 5.2, t)
    # discriminação
    box(57, 104, 537, 116)
    c.setFont("Helvetica-Bold", 7); c.drawCentredString(297 * S, Y(113), "Discriminação das Verbas")
    cols = [(57, 82, "Cod."), (82, 328, "Descrição"), (328, 380, "Referência"),
            (380, 455, "Provento"), (455, 537, "Desconto")]
    for a, b, t in cols:
        box(a, 116, b, 126, GREY if False else None)
        box(a, 126, b, 302)
        c.setFont("Helvetica-Bold", 4.8)
        if t in ("Cod.", "Descrição"):
            c.drawString(a * S + 2, Y(123), t)
        else:
            c.drawRightString(b * S - 2, Y(123), t)
    y = 134
    tp = td = 0
    for cod, desc, ref, prov, desc_v in d["verbas"]:
        c.setFont("Helvetica", 7.2)
        c.drawCentredString(69.5 * S, Y(y), cod)
        c.drawString(84 * S, Y(y), desc)
        c.drawCentredString(354 * S, Y(y), ref)
        if prov: c.drawRightString(447 * S, Y(y), fmt(prov)); tp += prov
        if desc_v: c.drawRightString(533 * S, Y(y), fmt(desc_v)); td += desc_v
        y += 10
    # totais
    box(57, 302, 380, 340)
    box(380, 302, 455, 322); box(455, 302, 537, 322); box(455, 322, 537, 340, GREY)
    c.setFont("Helvetica", 4.8)
    c.drawRightString(453 * S, Y(308), "Total de Proventos"); c.drawRightString(535 * S, Y(308), "Total de Descontos")
    c.drawRightString(535 * S, Y(328), "Líquido a Receber")
    c.setFont("Helvetica", 7.5)
    c.drawRightString(447 * S, Y(318), fmt(tp)); c.drawRightString(533 * S, Y(318), fmt(td))
    c.drawRightString(533 * S, Y(337), fmt(tp - td))
    # rodapé de bases
    bases = [(57, 135, "Salário Contratual", d["salario"]), (135, 208, "Base de Cálculo do INSS", d.get("b_inss","")),
             (208, 285, "Base de Cálculo do FGTS", d.get("b_fgts","")), (285, 335, "FGTS", d.get("fgts","")),
             (335, 440, "FGTS Contribuição Social", ""), (440, 537, "Base de Cálculo do IRRF(S)", "")]
    for a, b, t, v in bases:
        box(a, 340, b, 358)
        c.setFont("Helvetica", 4.6); c.drawCentredString((a + b) / 2 * S, Y(345.5), t)
        if v:
            c.setFont("Helvetica", 7.2); c.drawCentredString((a + b) / 2 * S, Y(355.5), v)


def gerar(lista, saida):
    c = canvas.Canvas(saida, pagesize=A4)
    for d in lista:
        recibo(c, d, 0)
        recibo(c, d, 402)
        c.showPage()
    c.save()


if __name__ == "__main__":
    # Uso: python recibo_fortes.py dados.json saida.pdf
    # dados.json = lista de recibos; cada um: {tipo, empregador, cnpj, admissao, competencia, empregado,
    #   cargo, lotacao, cpf, salario (texto "1.671,00"), b_inss, b_fgts, fgts (opc),
    #   verbas: [[cod, descricao, referencia, provento, desconto], ...]}  -> 1 página (2 vias) por recibo
    import json, sys
    gerar(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
