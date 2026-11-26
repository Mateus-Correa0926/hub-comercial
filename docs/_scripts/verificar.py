# -*- coding: utf-8 -*-
import sys
from openpyxl import load_workbook
sys.stdout.reconfigure(encoding="utf-8")
P = r"C:\hub-comercial\docs\Planilha_Estatistica_Elyplast.xlsx"
f = load_workbook(P)
v = load_workbook(P, data_only=True)
err = nones = nform = 0
for ws in f.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                nform += 1
                val = v[ws.title][c.coordinate].value
                if val is None:
                    nones += 1; print("NONE", ws.title, c.coordinate, c.value[:60])
                elif isinstance(val, str) and val.startswith("#"):
                    err += 1; print("ERR", ws.title, c.coordinate, val)
print("formulas", nform, "errors", err, "none", nones)
def show(sh, rng):
    for row in v[sh][rng]:
        print(sh, [c.value for c in row])
show("Medidas", "A5:C17"); show("Medidas", "A20:F27")
show("Regressao", "H5:I15")
show("Frequencias", "B4:B10"); show("Frequencias", "A14:I27"); show("Frequencias", "A28:F29")
show("Vendas_Mensais", "A5:H19")
show("Categorias", "A5:E14"); show("Categorias", "A17:C25"); show("Categorias", "A27:C33")
show("Dados_Mensais", "E2:E25")
print(f.sheetnames)
