"""Recibo de 13º para empregada(o) doméstica(o) (empregador pessoa física, folha do eSocial Doméstico).
Layout próprio do escritório (SEM logo/códigos do eSocial), via do empregado + via do empregador em 1 A4.
Uso: python recibo13_domestica.py dados.json saida.pdf
dados.json: {"nome","cpf","nis"(opc),"mat","adm":"dd/mm/aaaa","sal":1621.0,
             "valor"(opc, default sal),"avos":"12/12","desc13"(opc),"subtitulo"(opc),
             "emp":["NOME EMPREGADOR","CPF"], "inss_pct":7.5 (opc; 0 = sem INSS)}
INSS doméstico: tabela progressiva (até 1 SM = 7,5%) — conferir com a folha do mês no eSocial.
"""
import json, sys
from decimal import Decimal, ROUND_HALF_UP
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, black
from reportlab.lib.units import mm

W, H = A4; NAVY = HexColor("#1f2a7a"); GR = HexColor("#e6e6e6")
fmt = lambda v: "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
q = lambda v: float(Decimal(str(v)).quantize(Decimal("0.01"), ROUND_HALF_UP))

def rbox(c, x, y, w, h, lbl=None, val=None, r=3):
    c.setStrokeColor(NAVY); c.setLineWidth(0.9); c.roundRect(x, y, w, h, r, stroke=1, fill=0)
    if lbl: c.setFont("Helvetica", 6.5); c.setFillColor(black); c.drawString(x+3, y+h-7, lbl)
    if val: c.setFont("Helvetica-Bold", 8.5); c.drawString(x+6, y+3.5, val)

def via(c, top, d, quem):
    L = 15*mm; R = W-15*mm; y = top; emp = d["emp"]
    v13 = d.get("valor", d["sal"]); ins = q(v13 * d.get("inss_pct", 7.5) / 100)
    c.setFont("Helvetica", 6.5); c.drawRightString(R, y, quem); y -= 4*mm
    c.setFont("Helvetica-Bold", 12); c.drawString(L, y-5*mm, "Recibo de Pagamento")
    c.setFont("Helvetica", 8); c.drawString(L, y-9*mm, d.get("subtitulo", "13º Salário Integral"))
    rbox(c, R-85*mm, y-10*mm, 85*mm, 9*mm, "Competência"); c.setFont("Helvetica-Bold", 11); c.drawRightString(R-4, y-7.5*mm, d.get("competencia", "13º Salário/2026"))
    y -= 13*mm
    c.setStrokeColor(NAVY); c.roundRect(L, y-33*mm, R-L, 33*mm, 4, stroke=1, fill=0)
    c.setFont("Helvetica-Bold", 8); c.drawString(L+3, y-4*mm, "EMPREGADOR:")
    rbox(c, L+2, y-12*mm, 125*mm, 7*mm, "Nome:", emp[0]); rbox(c, L+130*mm, y-12*mm, R-L-132*mm, 7*mm, "CPF:", emp[1])
    c.setFont("Helvetica-Bold", 8); c.drawString(L+3, y-16*mm, "EMPREGADO:")
    rbox(c, L+2, y-24*mm, 100*mm, 7*mm, "Nome:", d["nome"]); rbox(c, L+104*mm, y-24*mm, 36*mm, 7*mm, "CPF:", d["cpf"]); rbox(c, L+142*mm, y-24*mm, R-L-144*mm, 7*mm, "NIS:", d.get("nis", ""))
    c.setFont("Helvetica", 7.5); c.drawString(L+3, y-30*mm, f"Matrícula: {d.get('mat','')}     Data de Admissão: {d.get('adm','')}     Referência: {d.get('avos','12/12')} avos     Salário contratual: {fmt(d['sal'])}")
    y -= 36*mm
    c.roundRect(L, y-70*mm, R-L, 70*mm, 4, stroke=1, fill=0)
    y -= 6*mm; c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString(L+50*mm, y, "DESCRIÇÃO"); c.drawCentredString(R-50*mm, y, "VENCIMENTO"); c.drawCentredString(R-18*mm, y, "DESCONTO")
    y -= 2.5*mm; c.setStrokeColor(black); c.setLineWidth(0.5); c.line(L+3, y, R-3, y)
    linhas = [(d.get("desc13", f"13º salário ({d.get('avos','12/12')} avos)"), v13, None)]
    if ins: linhas.append((f"Contribuição previdenciária do empregado (INSS) {d.get('inss_pct',7.5)}% s/ 13º", None, ins))
    for desc, v, ds in linhas:
        y -= 5.5*mm; c.setFillColor(GR); c.rect(L+3, y-1.5*mm, R-L-6, 5*mm, stroke=0, fill=1); c.setFillColor(black)
        c.setFont("Helvetica", 8); c.drawString(L+5, y, desc)
        if v: c.drawRightString(R-38*mm, y, fmt(v))
        if ds: c.drawRightString(R-6*mm, y, fmt(ds))
    y -= 12*mm; c.setFillColor(GR); c.rect(L+3, y-2*mm, R-L-6, 6*mm, stroke=0, fill=1); c.setFillColor(black)
    c.setFont("Helvetica-Bold", 9); c.drawString(L+5, y, "TOTAL"); c.drawRightString(R-38*mm, y, fmt(v13)); c.drawRightString(R-6*mm, y, fmt(ins))
    y -= 8*mm; c.setFont("Helvetica-Bold", 9.5); c.drawString(L+5, y, f"TOTAL LÍQUIDO:  {fmt(v13-ins)}")
    c.setStrokeColor(NAVY); c.setLineWidth(1.2); c.line(L+3, y-1.5*mm, R-3, y-1.5*mm)
    c.setFont("Helvetica", 7.5); c.drawRightString(R-5, y-6*mm, "Recebi o total líquido discriminado neste recibo.")
    c.drawRightString(R-5, y-14*mm, "______/______/_________")
    c.setStrokeColor(black); c.setLineWidth(0.5); c.line(R-85*mm, y-22*mm, R-5, y-22*mm)
    c.drawCentredString(R-45*mm, y-26*mm, "Assinatura do Trabalhador")

def gerar(d, out):
    c = canvas.Canvas(out, pagesize=A4)
    via(c, H-10*mm, d, "VIA DO EMPREGADO")
    c.setDash(3, 3); c.setStrokeColor(black); c.line(10*mm, H/2, W-10*mm, H/2); c.setDash()
    via(c, H/2-6*mm, d, "VIA DO EMPREGADOR"); c.save()

if __name__ == "__main__":
    gerar(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
