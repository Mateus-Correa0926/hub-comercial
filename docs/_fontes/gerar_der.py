"""Gera docs/_fontes/der.html (DER em SVG) a partir do esquema lido do SQL Server.
Uso: python -I gerar_der.py schema.txt saida.html"""
import sys, html

linhas = open(sys.argv[1], encoding='utf-8-sig').read().splitlines()
tabelas = {}
for l in linhas[2:]:
    if not l.strip() or l.startswith('t|name') or l.startswith('-'):
        if l.startswith('t|name'): break
        continue
    p = l.split('|')
    if len(p) < 6: continue
    t, col, tipo, nulo, chave, fk = p[:6]
    tabelas.setdefault(t, []).append((col, tipo, nulo, chave, fk))

W, HH, RH = 330, 36, 21
pos = {
    'usuario': (40, 70), 'representante': (430, 70), 'cliente': (820, 70), 'pedido': (1210, 70), 'item_pedido': (1600, 70),
    'log_auditoria': (1210, 545), 'meta': (430, 290), 'acao_contato': (820, 420), 'categoria': (1210, 420),
    'produto': (1600, 290), 'movimento_estoque': (1600, 560),
}
def caixa(t):
    x, y = pos[t]; return x, y, W, HH + RH * len(tabelas[t])

svg = []
# relacionamentos: (filha, mãe, lado da filha, lado da mãe, rota)
rel = [
    ('usuario', 'representante', 'r', 'l', None), ('cliente', 'representante', 'l', 'r', None),
    ('meta', 'representante', 't', 'b', None), ('pedido', 'cliente', 'l', 'r', None),
    ('acao_contato', 'cliente', 't', 'b', None), ('item_pedido', 'pedido', 'l', 'r', None),
    ('item_pedido', 'produto', 'b', 't', None), ('produto', 'categoria', 'l', 'r', None),
    ('movimento_estoque', 'produto', 't', 'b', None),
    ('acao_contato', 'usuario', 'l', 'r', 'baixo'), ('pedido', 'representante', 't', 't', 'cima'),
]
def ponto(t, lado, desloc=0):
    x, y, w, h = caixa(t)
    return {'l': (x, y + 60 + desloc), 'r': (x + w, y + 60 + desloc), 't': (x + w / 2 + desloc, y), 'b': (x + w / 2 + desloc, y + h)}[lado]

for f, m, lf, lm, rota in rel:
    a = ponto(f, lf, 40 if rota == 'cima' else (30 if (f, m) == ('acao_contato', 'usuario') else 0))
    b = ponto(m, lm, 40 if rota == 'cima' else 0)
    if rota == 'cima':
        d = f'M{a[0]},{a[1]} V30 H{b[0]} V{b[1]}'
    elif rota == 'baixo':
        x, y, w, h = caixa('usuario')
        b = (x + w / 2, y + h)
        d = f'M{a[0]},{a[1]} H{b[0]} V{b[1]}'
    elif lf in 'lr':
        mx = (a[0] + b[0]) / 2
        d = f'M{a[0]},{a[1]} H{mx} V{b[1]} H{b[0]}'
    else:
        my = (a[1] + b[1]) / 2
        d = f'M{a[0]},{a[1]} V{my} H{b[0]} V{b[1]}'
    svg.append(f'<path d="{d}" class="rel"/>')
    # cardinalidade: N na filha, 1 na mãe
    def rotulo(p, lado, txt):
        dx, dy = {'l': (-14, -6), 'r': (8, -6), 't': (6, -6), 'b': (6, 16)}[lado]
        return f'<text x="{p[0] + dx}" y="{p[1] + dy}" class="card">{txt}</text>'
    svg.append(rotulo(a, lf, 'N')); svg.append(rotulo(b, lm if rota != 'baixo' else 'b', '1'))

for t in pos:
    x, y, w, h = caixa(t)
    nn = t == 'item_pedido'
    svg.append(f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" class="caixa{" nn" if nn else ""}"/>')
    svg.append(f'<path d="M{x},{y + HH} H{x + w}" class="div"/>')
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{HH}" rx="12" class="topo{" nn" if nn else ""}"/>'
               f'<rect x="{x}" y="{y + HH - 12}" width="{w}" height="12" class="topo{" nn" if nn else ""}"/>')
    svg.append(f'<text x="{x + 14}" y="{y + 24}" class="nome">{t}</text>')
    if t == 'log_auditoria': svg.append(f'<text x="{x + w - 14}" y="{y + 24}" class="nnt" text-anchor="end">gravada pelo trigger</text>')
    if nn: svg.append(f'<text x="{x + w - 14}" y="{y + 24}" class="nnt" text-anchor="end">tabela associativa N × N</text>')
    for i, (col, tipo, nulo, chave, fk) in enumerate(tabelas[t]):
        yy = y + HH + RH * i + 15
        marca = 'PK' if chave == 'PK' else ('FK' if fk else ('UQ' if chave == 'UQ' else ''))
        cls = {'PK': 'pk', 'FK': 'fk', 'UQ': 'uq'}.get(marca, '')
        svg.append(f'<text x="{x + 12}" y="{yy}" class="tag {cls}">{marca}</text>')
        svg.append(f'<text x="{x + 42}" y="{yy}" class="col{" b" if marca == "PK" else ""}">{html.escape(col)}{"" if nulo == "NO" else "?"}</text>')
        svg.append(f'<text x="{x + w - 12}" y="{yy}" class="tipo" text-anchor="end">{html.escape(tipo)}</text>')
    svg.append('</g>')

LARG, ALT = 1970, 760
out = f'''<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#fff;font-family:"Segoe UI",Arial,sans-serif}}
.caixa{{fill:#fff;stroke:#c9d3cc;stroke-width:1.5}} .topo{{fill:#2f4a3a}} .topo.nn{{fill:#5f8a6e}}
.div{{stroke:#c9d3cc}} .nome{{fill:#fff;font-weight:700;font-size:15px}} .nnt{{fill:#e6efe9;font-size:11px}}
.col{{font-size:13px;fill:#1d2420}} .col.b{{font-weight:700}} .tipo{{font-size:12px;fill:#7a847e}}
.tag{{font-size:10px;font-weight:700;fill:#b0b7b2}} .tag.pk{{fill:#b07a23}} .tag.fk{{fill:#4d7a8f}} .tag.uq{{fill:#8e83b5}}
.rel{{fill:none;stroke:#5f8a6e;stroke-width:2}} .card{{font-size:13px;font-weight:700;fill:#2f4a3a}}
.leg{{font-size:12.5px;fill:#5f6862}}
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="{LARG}" height="{ALT}" viewBox="0 0 {LARG} {ALT}">
{''.join(svg)}
<g transform="translate(40,{ALT - 30})"><text class="leg"><tspan class="tag pk" style="font-size:12px">PK</tspan> chave primária   <tspan class="tag fk" style="font-size:12px">FK</tspan> chave estrangeira   <tspan class="tag uq" style="font-size:12px">UQ</tspan> valor único   ? aceita nulo   1 ── N  cardinalidade   ·   Banco HubComercial (SQL Server) · 11 tabelas</text></g>
</svg></body></html>'''
open(sys.argv[2], 'w', encoding='utf-8').write(out)
print('ok', len(tabelas), 'tabelas')
