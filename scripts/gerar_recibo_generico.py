#!/usr/bin/env python3
"""Recibo de Pagamento (Folha de Pagamento), 2 vias por A4."""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer, Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
fmt = lambda v: f"{v:,.2f}".replace(",","X").replace(".",",").replace("X",".")

def gerar(empresa, cnpj, func, comp, verbas, out):
    total = sum(v[3] for v in verbas); tf = fmt(total); w = A4[0]-30*mm; P = Paragraph
    doc = SimpleDocTemplate(out, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm)
    bc = ParagraphStyle('bc', fontName='Helvetica-Bold', fontSize=9, alignment=1)
    sm = ParagraphStyle('sm', fontName='Helvetica', fontSize=7.5)
    brd = [('BOX',(0,0),(-1,-1),.5,colors.black),('INNERGRID',(0,0),(-1,-1),.5,colors.black),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
           ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),('LEFTPADDING',(0,0),(-1,-1),4)]
    box = [('BOX',(0,0),(-1,-1),.5,colors.black),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),('LEFTPADDING',(0,0),(-1,-1),4)]
    def t(d,c,s=None):
        x = Table(d, colWidths=c); x.setStyle(TableStyle(s or brd)); return x
    cw = [w*.08,w*.37,w*.20,w*.175,w*.175]
    def make():
        r = [t([[P("<b>Recibo de Pagamento</b> ( Folha de Pagamento )",bc),P("Data e Assinatura &nbsp;&nbsp;&nbsp; ____/____/________",sm)]],[w*.65,w*.35]),
         t([[P(f"<b>Empregador</b> {empresa}",sm),P(f"<b>Inscrição</b> {'CPF' if len(cnpj)==14 else 'CNPJ'}: {cnpj}",sm),P(f"<b>Admissão</b> {func.get('adm','')}",sm),P(f"<b>Competência</b> {comp}",sm)]],[w*.35,w*.25,w*.15,w*.25]),
         t([[P(f"<b>Empregado</b> {func.get('cod','')} {func['nome']}",sm),P(f"<b>Cargo</b> {func.get('cargo','')}",sm),P(f"<b>Endereço</b> {func.get('end','')}" if func.get('end') else "<b>Lotação</b> GERAL",sm)]],[w*.45,w*.30,w*.25]),
         t([[P(f"<b>CPF:</b> {func['cpf']}",sm),P("<b>Banco</b>",sm),P("<b>Agência</b>",sm),P("<b>Conta</b>",sm),P("<b>Tipo de Conta</b>",sm)]],[w*.25,w*.20,w*.18,w*.18,w*.19]),
         t([[P("<b>Discriminação das Verbas</b>",bc)]],[w],[('BOX',(0,0),(-1,-1),.5,colors.black),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]),
         t([[P("<b>Cod.</b>",bc),P("<b>Descrição</b>",bc),P("<b>Referência</b>",bc),P("<b>Provento</b>",bc),P("<b>Desconto</b>",bc)]],cw)]
        for cod,desc,ref,val in verbas:
            r.append(t([[P(cod,sm),P(desc,sm),P(ref,sm),P(fmt(val),sm),P("",sm)]],cw))
        r += [t([[P(f"<b>Total de Proventos</b> {tf}",sm),P("<b>Total de Descontos</b> 0,00",sm)]],[w*.5,w*.5]),
         t([[P(f"<b>Líquido a Receber</b>  {tf}",sm)]],[w],box),
         t([[P(f"<b>Salário Contratual</b> {fmt(func['sal'])}",sm),P("<b>Base de Cálculo do INSS</b>",sm),P("<b>Base de Cálculo do FGTS</b>",sm),P("<b>FGTS</b>",sm),P("<b>FGTS Contribuição Social</b>",sm),P("<b>Base de Cálculo do IRRF</b>",sm)]],[w/6]*6)]
        return r
    sep = Table([["- "*55]],colWidths=[w],style=TableStyle([('FONTSIZE',(0,0),(-1,-1),7),('ALIGN',(0,0),(-1,-1),'CENTER')]))
    doc.build(make()+[Spacer(1,8*mm),sep,Spacer(1,5*mm)]+make())


if __name__ == "__main__":
    # Uso: python gerar_recibo_generico.py dados.json saida.pdf
    # dados.json: {"empresa","cnpj"(CNPJ ou CPF formatado),"func":{"cod","nome","cargo","cpf","sal","adm","end"},
    #              "comp":"Setembro de 2026","verbas":[["001","Salário Mensal","30 dia(s)",1200.0], ...]}
    import json, sys
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    gerar(d["empresa"], d["cnpj"], d["func"], d["comp"], [tuple(v) for v in d["verbas"]], sys.argv[2])
