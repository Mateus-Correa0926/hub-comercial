# -*- coding: utf-8 -*-
"""Gera Planilha_Estatistica_Elyplast.xlsx a partir do banco HubComercial (SQL Server local).

Uso: python gerar_planilha.py
Os números são de uma base FICTÍCIA (simulada) e as estatísticas ficam como fórmulas vivas.
"""
import io
import os
import tempfile
import math
import subprocess
import statistics as st
from datetime import date

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, ScatterChart, Reference, Series
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.trendline import Trendline
from openpyxl.chart.layout import Layout, ManualLayout
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUT = r"C:\hub-comercial\docs\Planilha_Estatistica_Elyplast.xlsx"
INI, FIM = "2025-11-01", "2026-10-31"   # 12 meses fechados (nov/2026 ainda em andamento)
MESES_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def sql(query, cols):
    tmp = os.path.join(tempfile.gettempdir(), "elyplast_sql_out.txt")
    subprocess.run(
        ["sqlcmd", "-S", "localhost", "-E", "-C", "-f", "65001", "-d", "HubComercial", "-b",
         "-W", "-h", "-1", "-s", "\t", "-Q", "SET NOCOUNT ON; " + query, "-o", tmp],
        check=True)
    with open(tmp, encoding="utf-8-sig") as fh:
        txt = fh.read()
    rows = [l.split("\t") for l in txt.splitlines() if l.strip()]
    return pd.DataFrame(rows, columns=cols)


# ---------------------------------------------------------------- dados
ped = sql(f"""
WITH cat AS (
  SELECT i.pedido_id, c.nome, SUM(i.quantidade*i.preco_unitario) v,
         ROW_NUMBER() OVER (PARTITION BY i.pedido_id ORDER BY SUM(i.quantidade*i.preco_unitario) DESC, c.nome) rn
  FROM item_pedido i JOIN produto pr ON pr.id=i.produto_id JOIN categoria c ON c.id=pr.categoria_id
  GROUP BY i.pedido_id, c.nome)
SELECT p.id, CONVERT(char(10),p.data_orcamento,23), CONVERT(char(10),p.data_faturamento,23),
       cl.razao_social, cl.uf, r.nome, cat.nome, p.valor_total
FROM pedido p JOIN cliente cl ON cl.id=p.cliente_id JOIN representante r ON r.id=p.representante_id
LEFT JOIN cat ON cat.pedido_id=p.id AND cat.rn=1
WHERE p.status='FATURADO' AND p.data_faturamento BETWEEN '{INI}' AND '{FIM}'
ORDER BY p.data_faturamento, p.id""",
          ["id", "dt_orc", "dt_fat", "cliente", "uf", "rep", "cat", "valor"])
ped["id"] = ped["id"].astype(int)
ped["valor"] = ped["valor"].astype(float)
ped["dt_orc"] = pd.to_datetime(ped["dt_orc"])
ped["dt_fat"] = pd.to_datetime(ped["dt_fat"])
ped["mes"] = ped["dt_fat"].dt.strftime("%Y-%m")

itens = sql(f"""
SELECT i.pedido_id, pr.sku, c.nome, i.quantidade, i.preco_unitario
FROM item_pedido i JOIN pedido p ON p.id=i.pedido_id JOIN produto pr ON pr.id=i.produto_id
JOIN categoria c ON c.id=pr.categoria_id
WHERE p.status='FATURADO' AND p.data_faturamento BETWEEN '{INI}' AND '{FIM}'
ORDER BY i.pedido_id, i.id""", ["pedido", "sku", "cat", "qtd", "preco"])
itens["pedido"] = itens["pedido"].astype(int)
itens["qtd"] = itens["qtd"].astype(int)
itens["preco"] = itens["preco"].astype(float)

meta = sql(f"""SELECT CONCAT(ano,'-',RIGHT('0'+CAST(mes AS varchar),2)), SUM(valor) FROM meta
WHERE DATEFROMPARTS(ano,mes,1) BETWEEN '{INI}' AND '{FIM}' GROUP BY ano, mes ORDER BY ano, mes""",
           ["mes", "meta"])
meta["meta"] = meta["meta"].astype(float)

cli = sql("""SELECT cliente_id, razao_social, uf, representante, compras, valor_total, ISNULL(ciclo_dias,''),
 dias_sem_comprar, situacao FROM vw_ciclo_cliente ORDER BY cliente_id""",
          ["id", "cliente", "uf", "rep", "compras", "valor", "ciclo", "dias_sem", "situacao"])

status = sql(f"""SELECT status, COUNT(*) FROM pedido WHERE data_orcamento BETWEEN '{INI}' AND '{FIM}'
GROUP BY status ORDER BY COUNT(*) DESC""", ["status", "n"])
status["n"] = status["n"].astype(int)

INI24 = "2024-11-01"
mens = sql(f"""SELECT FORMAT(data_faturamento,'yyyy-MM'), COUNT(*), SUM(valor_total) FROM pedido
WHERE status='FATURADO' AND data_faturamento BETWEEN '{INI24}' AND '{FIM}'
GROUP BY FORMAT(data_faturamento,'yyyy-MM') ORDER BY 1""", ["mes", "n", "v"])
mens["n"] = mens["n"].astype(int)
mens["v"] = mens["v"].astype(float)
assert len(mens) == 24

cats = sorted(itens["cat"].unique())
reps = sorted(ped["rep"].unique())
meses = list(meta["mes"])
assert len(meses) == 12 and set(ped["mes"]) == set(meses)
N = len(ped)
vals = ped["valor"].tolist()

# ---------------------------------------------------------------- estilos
FONT = "Arial"
AZUL = "1F4E78"
F_HDR = Font(name=FONT, bold=True, color="FFFFFF", size=10)
FILL_HDR = PatternFill("solid", fgColor=AZUL)
FILL_SUB = PatternFill("solid", fgColor="DDEBF7")
FILL_KEY = PatternFill("solid", fgColor="FFF2CC")
F_BASE = Font(name=FONT, size=10)
F_BOLD = Font(name=FONT, size=10, bold=True)
F_INPUT = Font(name=FONT, size=10, color="0000FF")
F_TIT = Font(name=FONT, size=14, bold=True, color=AZUL)
F_NOTA = Font(name=FONT, size=9, italic=True, color="595959")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BRL = '"R$" #,##0.00'
PCT = "0.0%"
INT = "#,##0"
DT = "dd/mm/yyyy"

wb = Workbook()
wb.remove(wb.active)


def header(ws, row, labels, col=1):
    for j, lab in enumerate(labels):
        c = ws.cell(row=row, column=col + j, value=lab)
        c.font, c.fill, c.border = F_HDR, FILL_HDR, BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = F_TIT
    if sub:
        ws["A2"] = sub
        ws["A2"].font = F_NOTA


def widths(ws, ws_widths):
    for k, v in ws_widths.items():
        ws.column_dimensions[k].width = v


def put(ws, ref, value, fmt=None, font=F_BASE, fill=None, border=True, align=None):
    c = ws[ref]
    c.value = value
    c.font = font
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if border:
        c.border = BOX
    if align:
        c.alignment = align
    return c


def fix_chart(ch, axes=True):
    ch.roundedCorners = False
    if ch.legend is not None:
        ch.legend.overlay = False
    if ch.title is not None:
        ch.title.overlay = False
    if axes:
        ch.x_axis.delete = False
        ch.y_axis.delete = False
        if ch.x_axis.title is not None:
            ch.x_axis.title.overlay = False
        if ch.y_axis.title is not None:
            ch.y_axis.title.overlay = False


WRAP = Alignment(wrap_text=True, vertical="top")

# ================================================================ Leia-me
ws = wb.create_sheet("Leia-me")
title(ws, "Estatística aplicada à gestão comercial – Elyplast Embalagens")
linhas = [
    ("Projeto", "Projeto de extensão – Fatec – componente Estatística (itens 5.1 a 5.6 do roteiro)."),
    ("Empresa estudada", "Elyplast, fabricante de embalagens plásticas (frascos, potes, tampas, válvulas, bisnagas etc.)."),
    ("ATENÇÃO", "TODOS OS NÚMEROS SÃO SIMULADOS. Os dados foram gerados artificialmente para o banco de demonstração "
                "HubComercial e não representam vendas, clientes ou metas reais da empresa."),
    ("Fonte dos dados", "Banco SQL Server 'HubComercial' (tabelas pedido, item_pedido, cliente, produto, categoria, "
                        "representante, meta e visão vw_ciclo_cliente), extraído em "
                        + date.today().strftime("%d/%m/%Y") + "."),
    ("Período analisado", "Pedidos FATURADOS com data de faturamento de 01/11/2025 a 31/10/2026 (12 meses fechados; "
                          "novembro/2026 ficou de fora por estar incompleto)."),
    ("Como funciona", "As abas 'Dados_...' guardam os dados brutos. Todas as estatísticas das demais abas são fórmulas "
                      "do Excel que apontam para essas células: se um dado bruto mudar, os resultados e gráficos se atualizam."),
    ("Cores", "Texto azul = dado digitado/importado (entrada). Texto preto = fórmula. Fundo amarelo = resultado-chave."),
    ("", ""),
    ("Aba", "O que mostra"),
    ("Dados_Pedidos", f"Um pedido faturado por linha ({N} pedidos): datas, mês, cliente, UF, representante, categoria "
                      "principal (a de maior valor no pedido), valor total e dias entre orçamento e faturamento (fórmula)."),
    ("Dados_Itens", f"Itens dos pedidos faturados ({len(itens)} linhas): SKU, categoria, quantidade, preço e valor (fórmula)."),
    ("Dados_Clientes", f"Situação de cada cliente no ciclo de compra ({len(cli)} clientes), vinda da visão vw_ciclo_cliente."),
    ("Dados_Mensais", "Nº de pedidos faturados e venda por mês, nov/2024 a out/2026 (24 meses, agregados por SQL), "
                      "usados na regressão. Os últimos 12 meses são conferidos contra Dados_Pedidos."),
    ("Vendas_Mensais", "Venda realizada x meta por mês, nº de pedidos, ticket médio e % da meta. Gráfico de linhas."),
    ("Categorias", "Venda por categoria de produto (gráfico de colunas) e clientes por situação do ciclo (gráfico de pizza)."),
    ("Frequencias", "Distribuição de frequências do valor dos pedidos (regra de Sturges): classes, fi, fri, Fi, Fri, "
                    "ponto médio e histograma."),
    ("Medidas", "Medidas de posição e dispersão do valor dos pedidos (média, mediana, moda, amplitude, variância, "
                "desvio-padrão, CV) com interpretação; e comparação por representante."),
    ("Regressao", "Regressão linear simples (24 meses): nº de pedidos no mês (X) x venda do mês (Y); equação, R², correlação, "
                  "previsão e gráfico de dispersão com linha de tendência."),
    ("Conclusoes", "Principais achados em linguagem simples, para apresentação."),
]
r = 3
for a, b in linhas:
    if a == "Aba":
        header(ws, r, ["Aba", "O que mostra"])
    elif a:
        put(ws, f"A{r}", a, font=F_BOLD, align=Alignment(vertical="top"))
        put(ws, f"B{r}", b, align=WRAP)
        if a == "ATENÇÃO":
            ws[f"A{r}"].font = Font(name=FONT, bold=True, color="C00000")
            ws[f"B{r}"].font = Font(name=FONT, bold=True, color="C00000")
            ws[f"B{r}"].fill = FILL_KEY
        ws.row_dimensions[r].height = max(15, 15 * math.ceil(len(b) / 95))
    r += 1
widths(ws, {"A": 20, "B": 100})

# ================================================================ Dados_Pedidos
ws = wb.create_sheet("Dados_Pedidos")
header(ws, 1, ["Pedido", "Data orçamento", "Data faturamento", "Mês (AAAA-MM)", "Cliente", "UF",
               "Representante", "Categoria principal", "Valor total (R$)", "Dias orçamento→faturamento"])
for i, p in enumerate(ped.itertuples(), start=2):
    ws.cell(i, 1, p.id)
    ws.cell(i, 2, p.dt_orc.date()).number_format = DT
    ws.cell(i, 3, p.dt_fat.date()).number_format = DT
    ws.cell(i, 4, p.mes)
    ws.cell(i, 5, p.cliente)
    ws.cell(i, 6, p.uf)
    ws.cell(i, 7, p.rep)
    ws.cell(i, 8, p.cat)
    ws.cell(i, 9, p.valor).number_format = BRL
    ws.cell(i, 10, f"=C{i}-B{i}").number_format = "0"
    for j in range(1, 10):
        ws.cell(i, j).font = F_INPUT
    ws.cell(i, 10).font = F_BASE
LAST = N + 1
ws.freeze_panes = "A2"
ws.auto_filter.ref = f"A1:J{LAST}"
widths(ws, {"A": 9, "B": 13, "C": 14, "D": 12, "E": 42, "F": 5, "G": 16, "H": 24, "I": 16, "J": 15})
ws.row_dimensions[1].height = 30
VAL = f"Dados_Pedidos!$I$2:$I${LAST}"
MES = f"Dados_Pedidos!$D$2:$D${LAST}"
REP = f"Dados_Pedidos!$G$2:$G${LAST}"
DIAS = f"Dados_Pedidos!$J$2:$J${LAST}"

# ================================================================ Dados_Itens
ws = wb.create_sheet("Dados_Itens")
header(ws, 1, ["Pedido", "SKU", "Categoria", "Quantidade", "Preço unitário (R$)", "Valor do item (R$)"])
for i, it in enumerate(itens.itertuples(), start=2):
    ws.cell(i, 1, it.pedido).font = F_INPUT
    ws.cell(i, 2, it.sku).font = F_INPUT
    ws.cell(i, 3, it.cat).font = F_INPUT
    c = ws.cell(i, 4, it.qtd); c.font = F_INPUT; c.number_format = INT
    c = ws.cell(i, 5, it.preco); c.font = F_INPUT; c.number_format = BRL
    c = ws.cell(i, 6, f"=D{i}*E{i}"); c.font = F_BASE; c.number_format = BRL
LAST_IT = len(itens) + 1
ws.freeze_panes = "A2"
ws.auto_filter.ref = f"A1:F{LAST_IT}"
widths(ws, {"A": 9, "B": 14, "C": 26, "D": 12, "E": 18, "F": 18})
ws.row_dimensions[1].height = 30

# ================================================================ Dados_Clientes
ws = wb.create_sheet("Dados_Clientes")
header(ws, 1, ["Cliente ID", "Cliente", "UF", "Representante", "Nº compras", "Valor total (R$)",
               "Ciclo médio (dias)", "Dias sem comprar", "Situação no ciclo"])
for i, c_ in enumerate(cli.itertuples(), start=2):
    vals_c = [int(c_.id), c_.cliente, c_.uf, c_.rep, int(c_.compras), float(c_.valor),
              int(c_.ciclo) if c_.ciclo not in ("", "NULL") else None,
              int(c_.dias_sem) if c_.dias_sem not in ("", "NULL") else None, c_.situacao]
    for j, v in enumerate(vals_c, start=1):
        cell = ws.cell(i, j, v)
        cell.font = F_INPUT
    ws.cell(i, 6).number_format = BRL
LAST_CL = len(cli) + 1
ws.freeze_panes = "A2"
ws.auto_filter.ref = f"A1:I{LAST_CL}"
widths(ws, {"A": 10, "B": 42, "C": 5, "D": 16, "E": 11, "F": 16, "G": 12, "H": 12, "I": 26})
ws.row_dimensions[1].height = 30
ws.cell(LAST_CL + 2, 1, "Fonte: visão vw_ciclo_cliente (histórico completo de compras de cada cliente, não só os 12 meses).").font = F_NOTA

# ================================================================ Dados_Mensais (24 meses, para a regressão)
ws = wb.create_sheet("Dados_Mensais")
header(ws, 1, ["Mês (AAAA-MM)", "Mês", "Nº de pedidos faturados", "Venda faturada (R$)",
               "Conferência com Dados_Pedidos"])
for i, m_ in enumerate(mens.itertuples(), start=2):
    y, mm = m_.mes.split("-")
    ws.cell(i, 1, m_.mes).font = F_INPUT
    ws.cell(i, 2, f"{MESES_PT[int(mm)-1]}/{y[2:]}").font = F_INPUT
    c = ws.cell(i, 3, m_.n); c.font = F_INPUT; c.number_format = INT
    c = ws.cell(i, 4, m_.v); c.font = F_INPUT; c.number_format = BRL
    c = ws.cell(i, 5, f'=IF(COUNTIFS({MES},A{i})=0,"(fora dos 12 meses detalhados)",'
                      f'IF(AND(COUNTIFS({MES},A{i})=C{i},ABS(SUMIFS({VAL},{MES},A{i})-D{i})<0.01),"OK","DIVERGE"))')
    c.font = F_BASE
LAST_MS = len(mens) + 1
ws.cell(LAST_MS + 2, 1, "Fonte: consulta SQL agregando a tabela pedido (status FATURADO) por mês de faturamento, "
                        "nov/2024 a out/2026. Usada na aba Regressao (24 pontos dão uma regressão mais confiável que 12).").font = F_NOTA
ws.freeze_panes = "A2"
widths(ws, {"A": 14, "B": 10, "C": 14, "D": 20, "E": 32})
ws.row_dimensions[1].height = 30

# ================================================================ Vendas_Mensais
ws = wb.create_sheet("Vendas_Mensais")
title(ws, "Venda realizada x meta – últimos 12 meses fechados",
      "Venda, nº de pedidos e ticket são fórmulas sobre a aba Dados_Pedidos. Meta (texto azul) vem da tabela 'meta' "
      "(soma dos 6 representantes). Valores simulados.")
header(ws, 4, ["Mês (chave)", "Mês", "Venda realizada (R$)", "Meta (R$)", "Nº de pedidos", "Ticket médio (R$)",
               "% da meta", "Diferença (R$)"])
R0 = 5
for k, m in enumerate(meses):
    r = R0 + k
    y, mm = m.split("-")
    put(ws, f"A{r}", m, font=F_INPUT)
    put(ws, f"B{r}", f"{MESES_PT[int(mm)-1]}/{y[2:]}", font=F_INPUT, align=Alignment(horizontal="center"))
    put(ws, f"C{r}", f"=SUMIFS({VAL},{MES},A{r})", BRL)
    put(ws, f"D{r}", float(meta.loc[meta.mes == m, "meta"].iloc[0]), BRL, font=F_INPUT)
    put(ws, f"E{r}", f"=COUNTIFS({MES},A{r})", INT)
    put(ws, f"F{r}", f"=IF(E{r}=0,0,C{r}/E{r})", BRL)
    put(ws, f"G{r}", f"=IF(D{r}=0,0,C{r}/D{r})", PCT)
    put(ws, f"H{r}", f"=C{r}-D{r}", BRL + ';[Red]-"R$" #,##0.00')
R1 = R0 + 11
RT = R1 + 1
put(ws, f"A{RT}", "Total", font=F_BOLD, fill=FILL_SUB)
put(ws, f"B{RT}", "12 meses", font=F_BOLD, fill=FILL_SUB)
put(ws, f"C{RT}", f"=SUM(C{R0}:C{R1})", BRL, F_BOLD, FILL_SUB)
put(ws, f"D{RT}", f"=SUM(D{R0}:D{R1})", BRL, F_BOLD, FILL_SUB)
put(ws, f"E{RT}", f"=SUM(E{R0}:E{R1})", INT, F_BOLD, FILL_SUB)
put(ws, f"F{RT}", f"=IF(E{RT}=0,0,C{RT}/E{RT})", BRL, F_BOLD, FILL_SUB)
put(ws, f"G{RT}", f"=IF(D{RT}=0,0,C{RT}/D{RT})", PCT, F_BOLD, FILL_SUB)
put(ws, f"H{RT}", f"=C{RT}-D{RT}", BRL + ';[Red]-"R$" #,##0.00', F_BOLD, FILL_SUB)
put(ws, f"A{RT+2}", "Meses com meta batida", font=F_BOLD)
put(ws, f"C{RT+2}", f'=COUNTIF(G{R0}:G{R1},">=1")', "0", fill=FILL_KEY)
put(ws, f"A{RT+3}", "Média mensal de venda", font=F_BOLD)
put(ws, f"C{RT+3}", f"=AVERAGE(C{R0}:C{R1})", BRL, fill=FILL_KEY)
put(ws, f"A{RT+4}", "Crescimento 1º → último mês", font=F_BOLD)
put(ws, f"C{RT+4}", f"=IF(C{R0}=0,0,C{R1}/C{R0}-1)", PCT, fill=FILL_KEY)
ws.freeze_panes = "A5"
widths(ws, {"A": 12, "B": 10, "C": 20, "D": 16, "E": 12, "F": 16, "G": 11, "H": 18})
ws.row_dimensions[4].height = 30

ch = LineChart()
ch.title = "Venda realizada x meta por mês (R$)"
ch.y_axis.title = "Valor (R$)"
ch.x_axis.title = "Mês"
ch.y_axis.number_format = '"R$" #,##0'
ch.y_axis.majorGridlines = ch.y_axis.majorGridlines
ch.add_data(Reference(ws, min_col=3, max_col=4, min_row=4, max_row=R1), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=2, min_row=R0, max_row=R1))
s0, s1 = ch.series
s0.graphicalProperties.line.solidFill = "1F4E78"; s0.graphicalProperties.line.width = 28000
s0.marker.symbol = "circle"; s0.marker.size = 6
s0.marker.graphicalProperties.solidFill = "1F4E78"; s0.marker.graphicalProperties.line.solidFill = "1F4E78"
s1.graphicalProperties.line.solidFill = "C00000"; s1.graphicalProperties.line.dashStyle = "dash"
s1.graphicalProperties.line.width = 22000
s0.smooth = False; s1.smooth = False
ch.legend.position = "b"
ch.height, ch.width = 9, 18
fix_chart(ch)
ws.add_chart(ch, "J4")

# ================================================================ Categorias
ws = wb.create_sheet("Categorias")
title(ws, "Venda por categoria e situação dos clientes",
      "Fórmulas SUMIFS/COUNTIFS sobre Dados_Itens e Dados_Clientes. Valores simulados.")
header(ws, 4, ["Categoria", "Venda (R$)", "Participação", "Qtde. de itens vendidos", "Nº de linhas de pedido"])
C0 = 5
ITCAT = f"Dados_Itens!$C$2:$C${LAST_IT}"
ITVAL = f"Dados_Itens!$F$2:$F${LAST_IT}"
ITQTD = f"Dados_Itens!$D$2:$D${LAST_IT}"
cat_ord = (itens.assign(v=itens.qtd * itens.preco).groupby("cat")["v"].sum().sort_values(ascending=False).index.tolist())
for k, cname in enumerate(cat_ord):
    r = C0 + k
    put(ws, f"A{r}", cname, font=F_INPUT)
    put(ws, f"B{r}", f"=SUMIFS({ITVAL},{ITCAT},A{r})", BRL)
    put(ws, f"C{r}", f"=IF($B${C0+len(cat_ord)}=0,0,B{r}/$B${C0+len(cat_ord)})", PCT)
    put(ws, f"D{r}", f"=SUMIFS({ITQTD},{ITCAT},A{r})", INT)
    put(ws, f"E{r}", f"=COUNTIFS({ITCAT},A{r})", INT)
C1 = C0 + len(cat_ord) - 1
CT = C1 + 1
put(ws, f"A{CT}", "Total", font=F_BOLD, fill=FILL_SUB)
put(ws, f"B{CT}", f"=SUM(B{C0}:B{C1})", BRL, F_BOLD, FILL_SUB)
put(ws, f"C{CT}", f"=SUM(C{C0}:C{C1})", PCT, F_BOLD, FILL_SUB)
put(ws, f"D{CT}", f"=SUM(D{C0}:D{C1})", INT, F_BOLD, FILL_SUB)
put(ws, f"E{CT}", f"=SUM(E{C0}:E{C1})", INT, F_BOLD, FILL_SUB)
put(ws, f"A{CT+1}", "Conferência: total = venda dos pedidos?", font=F_NOTA, border=False)
put(ws, f"B{CT+1}", f'=IF(ABS(B{CT}-SUM({VAL}))<0.01,"OK","DIVERGE")', font=F_NOTA, border=False)

# Situação dos clientes
S_HDR = CT + 4
header(ws, S_HDR, ["Situação do cliente no ciclo de compra", "Nº de clientes", "Participação"])
sit_ord = cli["situacao"].value_counts().index.tolist()
CLSIT = f"Dados_Clientes!$I$2:$I${LAST_CL}"
S0 = S_HDR + 1
for k, s in enumerate(sit_ord):
    r = S0 + k
    put(ws, f"A{r}", s, font=F_INPUT)
    put(ws, f"B{r}", f"=COUNTIFS({CLSIT},A{r})", INT)
    put(ws, f"C{r}", f"=IF($B${S0+len(sit_ord)}=0,0,B{r}/$B${S0+len(sit_ord)})", PCT)
S1 = S0 + len(sit_ord) - 1
put(ws, f"A{S1+1}", "Total", font=F_BOLD, fill=FILL_SUB)
put(ws, f"B{S1+1}", f"=SUM(B{S0}:B{S1})", INT, F_BOLD, FILL_SUB)
put(ws, f"C{S1+1}", f"=SUM(C{S0}:C{S1})", PCT, F_BOLD, FILL_SUB)

# Status dos orçamentos (tabela de apoio, valores digitados da consulta SQL)
T_HDR = S1 + 4
header(ws, T_HDR, ["Status dos orçamentos criados no período", "Nº de pedidos", "Participação"])
T0 = T_HDR + 1
nomes_status = {"FATURADO": "Faturado", "CANCELADO": "Cancelado", "PEDIDO": "Pedido (em produção)",
                "ORCAMENTO": "Orçamento em aberto"}
for k, s in enumerate(status.itertuples()):
    r = T0 + k
    put(ws, f"A{r}", nomes_status.get(s.status, s.status), font=F_INPUT)
    put(ws, f"B{r}", int(s.n), INT, font=F_INPUT)
    put(ws, f"C{r}", f"=IF($B${T0+len(status)}=0,0,B{r}/$B${T0+len(status)})", PCT)
T1 = T0 + len(status) - 1
put(ws, f"A{T1+1}", "Total", font=F_BOLD, fill=FILL_SUB)
put(ws, f"B{T1+1}", f"=SUM(B{T0}:B{T1})", INT, F_BOLD, FILL_SUB)
put(ws, f"C{T1+1}", f"=SUM(C{T0}:C{T1})", PCT, F_BOLD, FILL_SUB)
put(ws, f"A{T1+2}", "Contagem digitada a partir de consulta SQL na tabela pedido (orçamentos com data de orçamento "
                    "entre 01/11/2025 e 31/10/2026).", font=F_NOTA, border=False)
widths(ws, {"A": 40, "B": 18, "C": 13, "D": 16, "E": 14})
ws.row_dimensions[4].height = 30
ws.freeze_panes = "A5"

bc = BarChart()
bc.type = "col"
bc.title = "Venda por categoria de produto (R$)"
bc.y_axis.title = "Venda (R$)"
bc.x_axis.title = "Categoria"
bc.y_axis.number_format = '"R$" #,##0'
bc.add_data(Reference(ws, min_col=2, min_row=4, max_row=C1), titles_from_data=True)
bc.set_categories(Reference(ws, min_col=1, min_row=C0, max_row=C1))
bc.series[0].graphicalProperties.solidFill = "1F4E78"
bc.series[0].graphicalProperties.line.solidFill = "1F4E78"
bc.legend = None
bc.gapWidth = 60
bc.height, bc.width = 9, 18
fix_chart(bc)
ws.add_chart(bc, "G4")

pc = PieChart()
pc.title = "Clientes por situação no ciclo de compra"
pc.add_data(Reference(ws, min_col=2, min_row=S_HDR, max_row=S1), titles_from_data=True)
pc.set_categories(Reference(ws, min_col=1, min_row=S0, max_row=S1))
pc.dataLabels = DataLabelList()
pc.dataLabels.showPercent = True
pc.dataLabels.showVal = False
pc.dataLabels.showCatName = False
pc.dataLabels.showSerName = False
pc.dataLabels.showLeaderLines = True
pc.legend.position = "r"
pc.height, pc.width = 9, 18
fix_chart(pc, axes=False)
ws.add_chart(pc, "G23")

# ================================================================ Frequencias
ws = wb.create_sheet("Frequencias")
title(ws, "Distribuição de frequências – valor dos pedidos faturados (R$)",
      "Regra de Sturges: k = 1 + 3,322·log10(n), arredondado ao inteiro mais próximo. Amplitude de classe h arredondada para "
      "cima em múltiplos de R$ 500. Classes no formato [Li ; Ls) – inclui Li e exclui Ls (a última inclui o máximo).")
params = [
    ("n (nº de pedidos)", f"=COUNT({VAL})", INT),
    ("Valor mínimo", f"=MIN({VAL})", BRL),
    ("Valor máximo", f"=MAX({VAL})", BRL),
    ("Amplitude total (AT = máx − mín)", "=B6-B5", BRL),
    ("k = nº de classes (Sturges)", "=ROUND(1+3.322*LOG10(B4),0)", "0"),
    ("Limite inferior da 1ª classe", "=FLOOR(B5,500)", BRL),
    ("h = amplitude de classe", "=CEILING((B6-B9)/B8,500)", BRL),
]
for k, (lab, f, fmt) in enumerate(params):
    r = 4 + k
    put(ws, f"A{r}", lab, font=F_BOLD)
    put(ws, f"B{r}", f, fmt, fill=FILL_KEY)
# valores python para nº de classes
k_cls = round(1 + 3.322 * math.log10(N))
lo = math.floor(min(vals) / 500) * 500
h = math.ceil((max(vals) - lo) / k_cls / 500) * 500
assert lo + k_cls * h >= max(vals)

FH = 13
header(ws, FH, ["Classe", "Li (R$)", "Ls (R$)", "Faixa de valor", "Ponto médio xi (R$)", "fi",
                "fri (%)", "Fi (acumulada)", "Fri (% acumulada)"])
F0 = FH + 1
for i in range(k_cls):
    r = F0 + i
    put(ws, f"A{r}", i + 1, "0", align=Alignment(horizontal="center"))
    put(ws, f"B{r}", f"=$B$9+(A{r}-1)*$B$10", BRL)
    put(ws, f"C{r}", f"=B{r}+$B$10", BRL)
    put(ws, f"D{r}", f'=FIXED(B{r},0)&" a "&FIXED(C{r},0)', align=Alignment(horizontal="center"))
    put(ws, f"E{r}", f"=(B{r}+C{r})/2", BRL)
    if i < k_cls - 1:
        put(ws, f"F{r}", f'=COUNTIFS({VAL},">="&B{r},{VAL},"<"&C{r})', INT)
    else:
        put(ws, f"F{r}", f'=COUNTIFS({VAL},">="&B{r},{VAL},"<="&C{r})', INT)
    put(ws, f"G{r}", f"=IF($B$4=0,0,F{r}/$B$4)", PCT)
    put(ws, f"H{r}", f"=F{r}" if i == 0 else f"=H{r-1}+F{r}", INT)
    put(ws, f"I{r}", f"=IF($B$4=0,0,H{r}/$B$4)", PCT)
F1 = F0 + k_cls - 1
FT = F1 + 1
put(ws, f"A{FT}", "Total", font=F_BOLD, fill=FILL_SUB)
for col in "BCDE":
    put(ws, f"{col}{FT}", None, fill=FILL_SUB)
put(ws, f"F{FT}", f"=SUM(F{F0}:F{F1})", INT, F_BOLD, FILL_SUB)
put(ws, f"G{FT}", f"=SUM(G{F0}:G{F1})", PCT, F_BOLD, FILL_SUB)
put(ws, f"H{FT}", None, fill=FILL_SUB)
put(ws, f"I{FT}", None, fill=FILL_SUB)
put(ws, f"A{FT+1}", "Conferência", font=F_NOTA, border=False)
put(ws, f"B{FT+1}", f'=IF(F{FT}=B4,"OK: soma de fi = n","ERRO: revise as classes")', font=F_NOTA, border=False)
put(ws, f"A{FT+2}", "Conferência com FREQUENCY (matriz): soma =", font=F_NOTA, border=False)
# FREQUENCY sobre os limites superiores (exceto o último) – soma deve igualar n
put(ws, f"F{FT+2}", f"=SUMPRODUCT(FREQUENCY({VAL},C{F0}:C{F1-1}-0.001))", INT, font=F_NOTA, border=False)
put(ws, f"A{FT+3}", "Classe modal (maior fi)", font=F_BOLD)
put(ws, f"D{FT+3}", f"=INDEX(D{F0}:D{F1},MATCH(MAX(F{F0}:F{F1}),F{F0}:F{F1},0))", fill=FILL_KEY,
    align=Alignment(horizontal="center"))
widths(ws, {"A": 34, "B": 15, "C": 15, "D": 20, "E": 18, "F": 9, "G": 10, "H": 14, "I": 16})
ws.row_dimensions[FH].height = 30
ws.freeze_panes = f"A{F0}"

hc = BarChart()
hc.type = "col"
hc.title = "Histograma – valor dos pedidos faturados"
hc.y_axis.title = "Nº de pedidos (fi)"
hc.x_axis.title = "Faixa de valor do pedido (R$)"
hc.add_data(Reference(ws, min_col=6, min_row=FH, max_row=F1), titles_from_data=True)
hc.set_categories(Reference(ws, min_col=4, min_row=F0, max_row=F1))
hc.gapWidth = 0
hc.series[0].graphicalProperties.solidFill = "2E75B6"
hc.series[0].graphicalProperties.line.solidFill = "FFFFFF"
hc.series[0].graphicalProperties.line.width = 9525
hc.dataLabels = DataLabelList()
hc.dataLabels.showVal = True
hc.dataLabels.showSerName = False
hc.dataLabels.showCatName = False
hc.dataLabels.showLegendKey = False
hc.dataLabels.showPercent = False
hc.dataLabels.position = "outEnd"
hc.legend = None
hc.height, hc.width = 10, 20
fix_chart(hc)
ws.add_chart(hc, "K3")

# ================================================================ Medidas
ws = wb.create_sheet("Medidas")
title(ws, "Medidas de posição e de dispersão – valor dos pedidos faturados",
      "Todas as medidas são fórmulas sobre Dados_Pedidos!I (valor total). Interpretações escritas a partir dos "
      "valores calculados na geração da planilha (dados simulados).")

media = st.mean(vals); mediana = st.median(vals)
try:
    moda = st.mode(vals)
except Exception:
    moda = None
dp = st.stdev(vals); var = st.variance(vals); cv = dp / media
amp = max(vals) - min(vals)
q1, _, q3 = st.quantiles(vals, n=4, method="inclusive")
cnt_moda = vals.count(moda)


def brl(x):
    s = f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + s


def pct(x):
    return f"{x*100:.1f}".replace(".", ",") + "%"


header(ws, 4, ["Medida", "Função no Excel (pt-BR)", "Valor", "Interpretação"])
assim = "maior que a mediana: há alguns pedidos grandes puxando a média para cima (assimetria à direita)" \
    if media > mediana else "menor que a mediana (assimetria à esquerda)"
nivel_cv = "baixa (< 15%)" if cv < .15 else ("média (15% a 30%)" if cv < .30 else "alta (> 30%)")
medidas = [
    ("Nº de observações (n)", f"=COUNT({VAL})", INT, f"{N} pedidos faturados entre nov/2025 e out/2026."),
    ("Média aritmética", f"=AVERAGE({VAL})", BRL,
     f"Em média, cada pedido faturado vale {brl(media)}."),
    ("Mediana", f"=MEDIAN({VAL})", BRL,
     f"Metade dos pedidos vale até {brl(mediana)} e a outra metade vale mais. A média é {assim}."),
    ("Moda", f'=IFERROR(_xlfn.MODE.SNGL({VAL}),"sem moda")', BRL,
     (f"O valor que mais se repete é {brl(moda)} ({cnt_moda} pedidos). Como os valores são quase todos "
      "diferentes, a moda pontual diz pouco; a classe modal (aba Frequencias) é mais útil.") if moda else
     "Nenhum valor se repete; use a classe modal da aba Frequencias."),
    ("Valor mínimo", f"=MIN({VAL})", BRL, f"Menor pedido do período: {brl(min(vals))}."),
    ("Valor máximo", f"=MAX({VAL})", BRL, f"Maior pedido do período: {brl(max(vals))}."),
    ("Amplitude (máx − mín)", "=C10-C9", BRL,
     f"Entre o menor e o maior pedido há {brl(amp)} de diferença: a carteira tem pedidos de portes bem diferentes."),
    ("1º quartil (Q1)", f"=QUARTILE({VAL},1)", BRL, f"25% dos pedidos valem até {brl(q1)}."),
    ("3º quartil (Q3)", f"=QUARTILE({VAL},3)", BRL,
     f"75% dos pedidos valem até {brl(q3)}; os 50% do meio ficam entre {brl(q1)} e {brl(q3)}."),
    ("Variância amostral (s²)", f"=_xlfn.VAR.S({VAL})", '#,##0.00',
     "Média dos desvios ao quadrado (em R$²). Serve de base para o desvio-padrão; sozinha é difícil de interpretar."),
    ("Desvio-padrão amostral (s)", f"=_xlfn.STDEV.S({VAL})", BRL,
     f"Em geral, o valor de um pedido se afasta {brl(dp)} da média, para mais ou para menos."),
    ("Coeficiente de variação de Pearson (CV = s / média)", "=IF(C6=0,0,C15/C6)", PCT,
     f"CV de {pct(cv)}: dispersão {nivel_cv}. O valor dos pedidos é heterogêneo; a média sozinha não "
     "representa bem um pedido típico."),
    ("Dias médios orçamento → faturamento", f"=AVERAGE({DIAS})", "0.0",
     "Tempo médio entre o orçamento e o faturamento do pedido (ciclo de venda)."),
]
fmls_txt = ["=CONT.NÚM(valores)", "=MÉDIA(valores)", "=MED(valores)", "=MODO.ÚNICO(valores)", "=MÍNIMO(valores)",
            "=MÁXIMO(valores)", "=máx − mín", "=QUARTIL(valores;1)", "=QUARTIL(valores;3)", "=VAR.A(valores)",
            "=DESVPAD.A(valores)", "=desvio / média", "=MÉDIA(dias)"]
for k, ((lab, f, fmt, txt), ft) in enumerate(zip(medidas, fmls_txt)):
    r = 5 + k
    put(ws, f"A{r}", lab, font=F_BOLD, align=Alignment(vertical="center", wrap_text=True))
    put(ws, f"B{r}", ft.lstrip("="), font=Font(name="Consolas", size=9, color="595959"), align=Alignment(vertical="center"))
    key = lab.split(" (")[0] in ("Média aritmética", "Mediana", "Moda", "Desvio-padrão amostral", "Coeficiente de variação de Pearson")
    put(ws, f"C{r}", f, fmt, fill=FILL_KEY if key else None, align=Alignment(vertical="center"))
    put(ws, f"D{r}", txt, align=Alignment(wrap_text=True, vertical="center"))
    ws.row_dimensions[r].height = max(18, 14 * math.ceil(len(txt) / 80))
M_END = 5 + len(medidas) - 1
assert ws["A10"].value == "Valor máximo" and ws["A15"].value.startswith("Desvio") and ws["A6"].value.startswith("Média")

# Por representante
RH = M_END + 3
put(ws, f"A{RH-1}", "Medidas por representante (valor dos pedidos)", font=Font(name=FONT, size=12, bold=True, color=AZUL), border=False)
header(ws, RH, ["Representante", "Nº pedidos", "Venda total (R$)", "Média (R$)", "Desvio-padrão (R$)", "CV",
                "Venda / meta implícita"][:6])
for k, rp in enumerate(reps):
    r = RH + 1 + k
    put(ws, f"A{r}", rp, font=F_INPUT)
    put(ws, f"B{r}", f"=COUNTIFS({REP},A{r})", INT)
    put(ws, f"C{r}", f"=SUMIFS({VAL},{REP},A{r})", BRL)
    put(ws, f"D{r}", f"=IF(B{r}=0,0,C{r}/B{r})", BRL)
    put(ws, f"E{r}", f"=IF(B{r}<2,0,SQRT(SUMPRODUCT(({REP}=A{r})*({VAL}-D{r})^2)/(B{r}-1)))", BRL)
    put(ws, f"F{r}", f"=IF(D{r}=0,0,E{r}/D{r})", PCT)
RE = RH + len(reps)
put(ws, f"A{RE+1}", "Geral", font=F_BOLD, fill=FILL_SUB)
put(ws, f"B{RE+1}", f"=SUM(B{RH+1}:B{RE})", INT, F_BOLD, FILL_SUB)
put(ws, f"C{RE+1}", f"=SUM(C{RH+1}:C{RE})", BRL, F_BOLD, FILL_SUB)
put(ws, f"D{RE+1}", "=C6", BRL, F_BOLD, FILL_SUB)
put(ws, f"E{RE+1}", "=C15", BRL, F_BOLD, FILL_SUB)
put(ws, f"F{RE+1}", "=C16", PCT, F_BOLD, FILL_SUB)
put(ws, f"A{RE+2}", "Desvio-padrão por representante: s = RAIZ( SOMARPRODUTO((rep = nome)·(valor − média)²) / (n − 1) ).",
    font=F_NOTA, border=False)
widths(ws, {"A": 34, "B": 22, "C": 18, "D": 90, "E": 18, "F": 10})
ws.freeze_panes = "A5"

# ================================================================ Regressao
import numpy as np
b24, a24 = np.polyfit(mens.n, mens.v, 1)
r24 = float(np.corrcoef(mens.n, mens.v)[0, 1])
r12 = float(np.corrcoef(mens.n[-12:], mens.v[-12:])[0, 1])
forca = "muito forte" if abs(r24) >= .9 else "forte" if abs(r24) >= .7 else "moderada" if abs(r24) >= .5 else "fraca"
ws = wb.create_sheet("Regressao")
title(ws, "Regressão linear simples: nº de pedidos no mês (X) × venda do mês (Y)",
      "24 meses (nov/2024 a out/2026), vindos da aba Dados_Mensais. Pergunta: quanto a venda mensal depende da "
      "quantidade de pedidos faturados?")
header(ws, 4, ["Mês", "X = Nº de pedidos", "Y = Venda do mês (R$)", "Ŷ = venda estimada (R$)", "Resíduo (Y − Ŷ) (R$)"])
G0 = 5
NM = len(mens)
for k in range(NM):
    r = G0 + k
    src = 2 + k
    put(ws, f"A{r}", f"=Dados_Mensais!B{src}", align=Alignment(horizontal="center"))
    put(ws, f"B{r}", f"=Dados_Mensais!C{src}", INT)
    put(ws, f"C{r}", f"=Dados_Mensais!D{src}", BRL)
    put(ws, f"D{r}", f"=$I$6+$I$5*B{r}", BRL)
    put(ws, f"E{r}", f"=C{r}-D{r}", BRL + ';[Red]-"R$" #,##0.00')
G1 = G0 + NM - 1
XR, YR = f"$B${G0}:$B${G1}", f"$C${G0}:$C${G1}"
XR12, YR12 = f"$B${G1-11}:$B${G1}", f"$C${G1-11}:$C${G1}"
header(ws, 4, ["Resultado", "Valor", "Como ler"], col=8)
res = [
    (5, "Coeficiente angular (b) – SLOPE", f"=SLOPE({YR},{XR})", BRL,
     f"Cada pedido a mais no mês acrescenta, em média, cerca de {brl(b24)} à venda do mês."),
    (6, "Intercepto (a) – INTERCEPT", f"=INTERCEPT({YR},{XR})", BRL,
     "Valor da reta quando X = 0. Não tem sentido prático (não existe mês sem pedido); só posiciona a reta."),
    (7, "Equação da reta", '="Ŷ = "&FIXED(I6,2)&" + "&FIXED(I5,2)&" · X"', None, "Forma geral: Ŷ = a + b · X."),
    (8, "Coeficiente de correlação de Pearson (r) – CORREL", f"=CORREL({XR},{YR})", "0.0000",
     f"r = {r24:.2f}".replace(".", ",") + f": correlação positiva {forca} – meses com mais pedidos tendem a vender mais."),
    (9, "Coeficiente de determinação (R²) – RSQ", f"=RSQ({YR},{XR})", PCT,
     f"{pct(r24**2)} da variação da venda mensal é explicada pelo nº de pedidos; o restante vem do valor de cada pedido (ticket) e de outros fatores."),
    (10, "Conferência: r² = R²?", '=IF(ABS(I8^2-I9)<0.000001,"OK","DIVERGE")', None, ""),
    (11, "R² usando só os 12 meses mais recentes", f"=RSQ({YR12},{XR12})", PCT,
     f"Só {pct(r12**2)}: em 12 meses o nº de pedidos variou pouco (86 a 102), então o ticket pesou mais. "
     "Mais pontos e mais variação em X deixam a regressão mais confiável."),
    (13, "X escolhido para previsão (nº de pedidos)", 110, INT, "Altere este valor (célula amarela, texto azul)."),
    (14, "Previsão de venda – FORECAST.LINEAR", f"=_xlfn.FORECAST.LINEAR(I13,{YR},{XR})", BRL,
     "Venda estimada para um mês com esse nº de pedidos."),
    (15, "Conferência pela equação (a + b·X)", "=I6+I5*I13", BRL, "Deve ser igual à previsão acima."),
]
for r, lab, f, fmt, txt in res:
    put(ws, f"H{r}", lab, font=F_BOLD, align=Alignment(wrap_text=True, vertical="center"))
    put(ws, f"I{r}", f, fmt, fill=FILL_KEY if r in (5, 6, 7, 8, 9, 14) else None, align=Alignment(vertical="center"))
    put(ws, f"J{r}", txt, align=Alignment(wrap_text=True, vertical="center"))
    ws.row_dimensions[r].height = max(18, 13 * math.ceil(len(txt) / 62))
ws["I13"].font = F_INPUT
ws["I13"].fill = PatternFill("solid", fgColor="FFFF00")
ws["I7"].alignment = Alignment(horizontal="center", vertical="center")
widths(ws, {"A": 10, "B": 14, "C": 20, "D": 20, "E": 20, "F": 3, "G": 3, "H": 40, "I": 26, "J": 62})
ws.row_dimensions[4].height = 30
ws.freeze_panes = "A5"

sc = ScatterChart()
sc.title = "Nº de pedidos × venda mensal (com reta de regressão)"
sc.style = 13
sc.x_axis.title = "Nº de pedidos faturados no mês (X)"
sc.y_axis.title = "Venda do mês (R$) (Y)"
sc.y_axis.number_format = '"R$" #,##0'
xs = Reference(ws, min_col=2, min_row=G0, max_row=G1)
ys = Reference(ws, min_col=3, min_row=G0, max_row=G1)
ser = Series(ys, xs, title="Meses (nov/24 a out/26)")
ser.marker.symbol = "circle"
ser.marker.size = 8
ser.marker.graphicalProperties.solidFill = "1F4E78"
ser.marker.graphicalProperties.line.solidFill = "1F4E78"
ser.graphicalProperties.line.noFill = True
ser.trendline = Trendline(trendlineType="linear", dispEq=True, dispRSqr=True)
ser.trendline.spPr = None
sc.series.append(ser)
sc.x_axis.scaling.min = 10 * (min(mens.n) // 10)
sc.x_axis.scaling.max = 10 * (max(mens.n) // 10 + 1)
sc.y_axis.scaling.min = 100000 * (min(mens.v) // 100000)
sc.legend.position = "b"
sc.height, sc.width = 10, 20
fix_chart(sc)
ws.add_chart(sc, "H18")

# ================================================================ Conclusoes (preenchida depois)
ws = wb.create_sheet("Conclusoes")
wb._meta_python = dict(media=media, mediana=mediana, moda=moda, dp=dp, cv=cv, amp=amp, q1=q1, q3=q3, n=N,
                       mn=min(vals), mx=max(vals), cnt_moda=cnt_moda)

import json, pickle
mon = ped.groupby("mes").agg(n=("valor", "size"), v=("valor", "sum")).reset_index().merge(meta, on="mes")
import numpy as np
b, a, r_ = b24, a24, r24
catv = itens.assign(v=itens.qtd * itens.preco).groupby("cat")["v"].sum().sort_values(ascending=False)
sitc = cli["situacao"].value_counts()
batidas = int((mon.v >= mon.meta).sum())
tot_v, tot_m = mon.v.sum(), mon.meta.sum()
canc = int(status.loc[status.status == "CANCELADO", "n"].sum()); tot_st = int(status.n.sum())
risco = int(sitc.get("Risco de churn", 0) + sitc.get("Recorrente atrasado", 0))
prev = a + b * 110
dias_med = (ped.dt_fat - ped.dt_orc).dt.days.mean()
best_rep = ped.groupby("rep")["valor"].sum().idxmax()

fis = [sum(1 for v in vals if lo + i*h <= v < lo + (i+1)*h or (i == k_cls-1 and v == lo + (i+1)*h))
       for i in range(k_cls)]
assert sum(fis) == N
imod = fis.index(max(fis))
abaixo = sum(1 for v in vals if v < lo + 5*h)
acima = sum(1 for v in vals if v > lo + 8*h)


def num(x):
    return f"{x:.2f}".replace(".", ",")


title(ws, "Conclusões (para leitura na apresentação)",
      "Texto escrito a partir dos resultados calculados nas outras abas. Lembrete: dados simulados.")
concl = [
    f"No período de nov/2025 a out/2026 a Elyplast (dados simulados) faturou {brl(tot_v)} em {N} pedidos, "
    f"o que dá {pct(tot_v/tot_m)} da meta somada do ano ({brl(tot_m)}); a meta foi batida em {batidas} dos 12 meses.",
    f"O pedido médio vale {brl(media)}, mas a mediana é {brl(mediana)}: como a média é "
    f"{'maior' if media > mediana else 'menor'} que a mediana, existem pedidos grandes que puxam a média "
    f"{'para cima' if media > mediana else 'para baixo'} (distribuição assimétrica à direita).",
    f"O desvio-padrão é {brl(dp)} e o coeficiente de variação é {pct(cv)}: a dispersão é {nivel_cv.split(' (')[0]}, "
    f"ou seja, os pedidos variam muito de tamanho (de {brl(min(vals))} a {brl(max(vals))}).",
    f"Na tabela de frequências (Sturges, {k_cls} classes de {brl(h)}), a classe com mais pedidos é de "
    f"{brl(lo+imod*h)} a {brl(lo+(imod+1)*h)} ({fis[imod]} pedidos, {pct(fis[imod]/N)}). {pct(abaixo/N)} dos pedidos "
    f"valem menos de {brl(lo+5*h)} e só {pct(acima/N)} passam de {brl(lo+8*h)}: o histograma tem 'cauda' à direita.",
    f"A categoria que mais vende é {catv.index[0]} ({pct(catv.iloc[0]/catv.sum())} da venda), seguida de "
    f"{catv.index[1]} ({pct(catv.iloc[1]/catv.sum())}). As duas juntas somam {pct(catv.iloc[:2].sum()/catv.sum())}.",
    f"Na regressão (24 meses), cada pedido a mais no mês acrescenta cerca de {brl(b)} à venda "
    f"(Ŷ = {brl(a)[3:]} + {brl(b)[3:]} · X). A correlação é r = {num(r_)} ({forca}) e R² = {pct(r_**2)}: "
    f"o nº de pedidos explica cerca de {pct(r_**2)} da variação da venda mensal.",
    f"Usando a reta, um mês com 110 pedidos faturados deve vender cerca de {brl(prev)}. Para crescer, a equipe "
    f"precisa aumentar a quantidade de pedidos (converter mais orçamentos) e, ao mesmo tempo, o valor de cada pedido.",
    f"Atenção à carteira: {risco} de {len(cli)} clientes ({pct(risco/len(cli))}) estão 'em risco de churn' ou "
    f"'recorrente atrasado'; e {canc} de {tot_st} orçamentos do período ({pct(canc/tot_st)}) foram cancelados.",
]
for k, t in enumerate(concl):
    r = 4 + k
    put(ws, f"A{r}", k + 1, "0", F_BOLD, align=Alignment(horizontal="center", vertical="top"))
    put(ws, f"B{r}", t, align=WRAP)
    ws.row_dimensions[r].height = 15 * math.ceil(len(t) / 100) + 6
widths(ws, {"A": 5, "B": 110})

for w in wb.worksheets:
    w.sheet_view.showGridLines = w.title.startswith("Dados_")
wb.active = 0
wb.save(OUT)
print(json.dumps(dict(N=N, itens=len(itens), k=k_cls, lo=lo, h=h, media=media, mediana=mediana, moda=moda,
                      cnt_moda=cnt_moda, dp=dp, cv=cv, a=a, b=b, r=r_, r2=r_**2, prev=prev, best_rep=best_rep,
                      dias=dias_med, mon_n=mon.n.tolist()), default=str, indent=1))
