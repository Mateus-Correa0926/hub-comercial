#!/usr/bin/env python3
"""Gera o 02_dados.sql com dados FICTÍCIOS para o Hub Comercial.

Nenhum nome, CNPJ ou valor vem de empresa real. As datas são gravadas como
"dias atrás" em relação ao dia em que o script SQL for executado, então a base
sempre parece atual. A semente fixa faz o arquivo sair igual toda vez.

Uso:  python3 gerar_dados.py > 02_dados.sql   (o arquivo já vem pronto no repositório)
"""
import random
import sys

random.seed(2026)
HIST = 730  # dias de histórico

SENHA = "$2b$10$HrSeAx4orc.gTXNhBKzjA.fQxjl72rOwCikhdAG8nKY3GXNNvqsee"  # 123456

REPS = ["Ana Souza", "Bruno Lima", "Carla Mendes", "Diego Rocha", "Elaine Castro", "Fábio Nunes"]

CATEGORIAS = {
    "Frascos": [("Frasco PET 30 ml cristal", 0.48, 2000), ("Frasco PET 60 ml cristal", 0.62, 2000),
                ("Frasco PET 100 ml cristal", 0.79, 1000), ("Frasco PET 250 ml cristal", 1.15, 1000),
                ("Frasco PET 500 ml cristal", 1.68, 500), ("Frasco PET 1 L cristal", 2.35, 500),
                ("Frasco PEAD 100 ml branco", 0.85, 1000), ("Frasco PEAD 250 ml branco", 1.22, 1000),
                ("Frasco PEAD 500 ml branco", 1.74, 500), ("Frasco PEAD 1 L branco", 2.48, 500),
                ("Frasco PET 30 ml âmbar", 0.55, 2000), ("Frasco PET 100 ml âmbar", 0.92, 1000)],
    "Potes": [("Pote 30 g branco", 0.74, 1000), ("Pote 50 g branco", 0.98, 1000),
              ("Pote 100 g branco", 1.36, 500), ("Pote 250 g branco", 1.95, 500),
              ("Pote 500 g branco", 2.80, 300), ("Pote 1 kg branco", 4.10, 200),
              ("Pote 50 g cristal", 1.12, 1000), ("Pote 250 g preto", 2.25, 500)],
    "Tampas": [("Tampa flip-top 24 mm branca", 0.31, 3000), ("Tampa disc-top 24 mm preta", 0.36, 3000),
               ("Tampa rosca 28 mm branca", 0.22, 5000), ("Tampa lacre 38 mm branca", 0.27, 3000),
               ("Batoque 24 mm", 0.09, 5000), ("Tampa flip-top 28 mm dourada", 0.44, 2000)],
    "Válvulas": [("Válvula pump 24 mm branca", 1.48, 1000), ("Válvula spray 20 mm preta", 1.32, 1000),
                 ("Válvula espumadora 43 mm", 3.95, 300), ("Gatilho 28 mm branco", 2.10, 500),
                 ("Válvula pump 28 mm dourada", 1.89, 500)],
    "Bisnagas": [("Bisnaga 30 g branca", 0.88, 1000), ("Bisnaga 60 g branca", 1.14, 1000),
                 ("Bisnaga 120 g branca", 1.52, 500), ("Bisnaga 200 g branca", 1.96, 500)],
    "Embalagens flexíveis": [("Saco stand-up 100 g", 0.58, 2000), ("Saco stand-up 250 g", 0.76, 1000),
                             ("Saco stand-up 500 g", 0.99, 1000), ("Saco stand-up 1 kg", 1.38, 500)],
    "Conta-gotas e aplicadores": [("Conta-gotas 30 ml âmbar", 1.75, 500), ("Aplicador roll-on 50 ml", 1.28, 1000),
                                  ("Frasco spray nasal 30 ml", 1.60, 500), ("Seringa dosadora 10 ml", 0.66, 2000)],
    "Caixas e acessórios": [("Caixa de embarque 30x20x20", 2.90, 200), ("Lacre termoencolhível 38 mm", 0.05, 10000),
                            ("Espátula cosmética", 0.12, 5000), ("Rótulo adesivo 60x40", 0.07, 10000)],
}

PREFIXOS = ["Aurora", "Bela Flor", "Serra Azul", "Vitalis", "Monte Verde", "Lumina", "Raízes", "Brisa",
            "Essenza", "Pura Vida", "Jardim", "Solaris", "Nativa", "Cristal", "Harmonia", "Vida Leve",
            "Flor de Lis", "Boa Fórmula", "Rio Claro", "Estrela", "Dona Rosa", "Alquimia", "Terra Boa",
            "Oásis", "Primavera", "Santa Clara", "Vila Nova", "Magistral", "Equilíbrio", "Ipê Amarelo",
            "Girassol", "Mundo Verde", "Arte e Aroma", "Novo Tempo", "Bem Natural", "Savana", "Doce Mel",
            "Imperial", "Colibri", "Maré Alta", "Campo Belo", "Veredas", "Aroma Fino", "Zênite", "Orvalho"]
SEGMENTOS = [("Cosméticos", "Cosméticos Ltda"), ("Farmácia de Manipulação", "Farmácia de Manipulação Ltda"),
             ("Laboratório", "Laboratório Ltda"), ("Alimentos", "Indústria de Alimentos Ltda"),
             ("Química", "Produtos Químicos Ltda"), ("Perfumaria", "Perfumaria Eireli"),
             ("Pet", "Produtos Pet Ltda"), ("Suplementos", "Suplementos ME")]
CIDADES = [("São José do Rio Preto", "SP")] * 6 + [("Ribeirão Preto", "SP")] * 3 + [("Catanduva", "SP")] * 2 + [
    ("Votuporanga", "SP"), ("Araçatuba", "SP"), ("Bauru", "SP"), ("Campinas", "SP"), ("São Paulo", "SP"),
    ("São Paulo", "SP"), ("Barretos", "SP"), ("Mirassol", "SP"), ("Franca", "SP"), ("Uberlândia", "MG"),
    ("Uberaba", "MG"), ("Belo Horizonte", "MG"), ("Londrina", "PR"), ("Maringá", "PR"), ("Curitiba", "PR"),
    ("Goiânia", "GO"), ("Campo Grande", "MS"), ("Três Lagoas", "MS"), ("Rio de Janeiro", "RJ")]
MOTIVOS_CANCEL = ["Preço acima do concorrente", "Prazo de entrega longo", "Fechou com outro fornecedor",
                  "Produto sem estoque", "Projeto do cliente adiado", "Cliente não respondeu"]


def q(s):
    return "N'" + s.replace("'", "''") + "'"


def sem_acento(s):
    de, para = "áàâãéêíóôõúçÁÉÍÓÚÇ", "aaaaeeiooouc" + "AEIOUC"
    return "".join(para[de.index(c)] if c in de else c for c in s)


out = []
w = out.append


def lote(tabela, colunas, linhas, tam=800, identidade=True, datas=False):
    """Grava INSERTs em lotes (o SQL Server aceita no máximo 1000 linhas por VALUES)."""
    for i in range(0, len(linhas), tam):
        if identidade:
            w(f"SET IDENTITY_INSERT dbo.{tabela} ON;")
        if datas:
            w("DECLARE @h DATE = CAST(GETDATE() AS DATE);")
        w(f"INSERT INTO dbo.{tabela} ({colunas}) VALUES")
        w(",\n".join(linhas[i:i + tam]) + ";")
        if identidade:
            w(f"SET IDENTITY_INSERT dbo.{tabela} OFF;")
        w("GO")


def dia(n):
    return f"DATEADD(DAY,-{n},@h)"


# ---------------- cadastros ----------------
w("/* =====================================================================")
w("   HUB COMERCIAL - Script 02: injeção de dados (TODOS FICTÍCIOS)")
w("   Gerado por gerar_dados.py. Execute depois do 01_tabelas.sql.")
w("   As datas são relativas ao dia da execução: rode de novo antes da")
w("   apresentação se quiser a base 'fresca'.")
w("   Usuários: gestor / ana / bruno / carla / diego / elaine / fabio")
w("   Senha de todos: 123456")
w("   ===================================================================== */")
w("USE HubComercial;")
w("GO")
w("SET NOCOUNT ON;")
w("GO")

lote("representante", "id, nome, email, telefone", [
    f"({i},{q(n)},'{sem_acento(n.split()[0]).lower()}@hubcomercial.exemplo','(17) 9{random.randint(9000, 9999)}-{random.randint(1000, 9999)}')"
    for i, n in enumerate(REPS, 1)])

usuarios = [f"(1,N'Marina Alves','gestor@hubcomercial.exemplo','gestor','{SENHA}',N'A senha de teste do projeto','GESTOR',NULL)"]
for i, n in enumerate(REPS, 1):
    login = sem_acento(n.split()[0]).lower()
    usuarios.append(f"({i + 1},{q(n)},'{login}@hubcomercial.exemplo','{login}','{SENHA}',N'A senha de teste do projeto','RCA',{i})")
lote("usuario", "id, nome, email, login, senha_hash, lembrete_senha, perfil, representante_id", usuarios)

lote("categoria", "id, nome", [f"({i},{q(c)})" for i, c in enumerate(CATEGORIAS, 1)])

produtos = []  # (id, preco, lote_padrao)
linhas = []
pid = 0
for ci, (cat, itens) in enumerate(CATEGORIAS.items(), 1):
    for desc, preco, lote_padrao in itens:
        pid += 1
        minimo = lote_padrao * 2
        estoque = lote_padrao * random.randint(8, 40)
        if pid in (5, 18, 29, 41):          # alguns abaixo do mínimo, para a tela mostrar alerta
            estoque = int(lote_padrao * random.choice([0.4, 0.8, 1.2]))
        linhas.append(f"({pid},'EMB-{pid:04d}',{q(desc)},{ci},{preco:.2f},{estoque},{minimo})")
        produtos.append((pid, preco, lote_padrao, estoque))
lote("produto", "id, sku, descricao, categoria_id, preco, estoque, estoque_minimo", linhas)

# ---------------- clientes e o comportamento de compra de cada um ----------------
N_CLIENTES = 150
PERFIS = (["regular"] * 38 + ["atrasado"] * 10 + ["irregular"] * 22 + ["churn"] * 12 +
          ["unica_antiga"] * 8 + ["unica_recente"] * 4 + ["novo"] * 6)
nomes_usados, cnpjs = set(), set()
clientes, linhas = [], []
for cid in range(1, N_CLIENTES + 1):
    while True:
        pre, (seg_curto, seg_longo) = random.choice(PREFIXOS), random.choice(SEGMENTOS)
        if (pre, seg_curto) not in nomes_usados:
            nomes_usados.add((pre, seg_curto))
            break
    while True:
        cnpj = f"{random.randint(10, 99)}{random.randint(100000, 999999)}0001{random.randint(10, 99)}"
        if cnpj not in cnpjs:
            cnpjs.add(cnpj)
            break
    cidade, uf = random.choice(CIDADES)
    rep = random.choices(range(1, 7), weights=[24, 20, 18, 16, 12, 10])[0]
    perfil = random.choice(PERFIS)
    dominio = sem_acento(pre).lower().replace(" ", "")
    linhas.append(f"({cid},{q(pre + ' ' + seg_longo)},{q(pre + ' ' + seg_curto)},'{cnpj}',{q(cidade)},'{uf}',"
                  f"'({random.randint(11, 67)}) 3{random.randint(100, 999)}-{random.randint(1000, 9999)}',"
                  f"'compras@{dominio}{cid}.exemplo',{rep})")
    clientes.append((cid, rep, perfil))
lote("cliente", "id, razao_social, fantasia, cnpj, cidade, uf, telefone, email, representante_id", linhas)

pedidos, itens, contatos = [], [], []
ped_id = 0
item_id = 0


def novo_pedido(cid, rep, favoritos, desconto, dias_atras, status, sempre_todos=False):
    """Monta um pedido com os produtos favoritos do cliente."""
    global ped_id, item_id
    escolhidos = [f for k, f in enumerate(favoritos) if k == 0 or sempre_todos or random.random() < f[2]]
    tendencia = 1 + 0.30 * (HIST - dias_atras) / HIST          # a empresa cresce ~30% no período
    ped_id += 1
    total = 0.0
    for prod, lote_cli, _ in escolhidos:
        _, preco, _, _ = produtos[prod - 1]
        qtd = max(50, int(round(lote_cli * tendencia * random.lognormvariate(0, 0.18) / 50.0)) * 50)
        pu = round(preco * desconto, 2)
        item_id += 1
        itens.append(f"({item_id},{ped_id},{prod},{qtd},{pu:.2f})")
        total += qtd * pu
    if status == "FATURADO":
        orc = min(HIST + 10, dias_atras + random.choice([0, 0, 1, 1, 2, 3, 4, 6]))
        pedidos.append(f"({ped_id},{cid},{rep},{dia(orc)},'FATURADO',{dia(dias_atras)},NULL,NULL,{total:.2f})")
    elif status == "CANCELADO":
        canc = max(0, dias_atras - random.randint(2, 20))
        pedidos.append(f"({ped_id},{cid},{rep},{dia(dias_atras)},'CANCELADO',NULL,{dia(canc)},"
                       f"{q(random.choice(MOTIVOS_CANCEL))},{total:.2f})")
    else:
        pedidos.append(f"({ped_id},{cid},{rep},{dia(dias_atras)},'ORCAMENTO',NULL,NULL,NULL,{total:.2f})")


ativos = []  # clientes que servem para receber orçamento em aberto
for cid, rep, perfil in clientes:
    n_fav = random.randint(2, 5)
    favoritos = []
    for k, prod in enumerate(random.sample(range(1, len(produtos) + 1), n_fav)):
        lote_cli = produtos[prod - 1][2] * random.choice([0.5, 1, 1, 2, 3])
        favoritos.append((prod, lote_cli, 1.0 if k == 0 else random.uniform(0.45, 0.95)))
    desconto = random.choice([1.0, 1.0, 0.97, 0.95, 0.92])

    if perfil.startswith("unica"):
        d = random.randint(100, HIST) if perfil == "unica_antiga" else random.randint(5, 80)
        novo_pedido(cid, rep, favoritos, desconto, d, "FATURADO")
        if perfil == "unica_recente":
            ativos.append((cid, rep, favoritos, desconto))
        continue

    ciclo = random.randint(18, 75)
    if perfil == "novo":
        ciclo, inicio = random.randint(18, 35), random.randint(45, 110)
    else:
        inicio = random.choice([HIST, HIST, HIST - random.randint(0, 60), random.randint(250, HIST)])
    desvio = ciclo * (random.uniform(0.40, 0.70) if perfil == "irregular" else random.uniform(0.06, 0.18))
    # até onde o cliente comprou: quem está atrasado ou em churn parou antes de hoje
    corte = 0
    if perfil == "atrasado":
        corte = int(ciclo * random.uniform(1.25, 2.2))
    elif perfil == "churn":
        corte = min(HIST - 150, int(ciclo * random.uniform(2.8, 7)))
    t = float(inicio)
    while t >= corte:
        novo_pedido(cid, rep, favoritos, desconto, int(t), "FATURADO")
        t -= max(4.0, random.gauss(ciclo, desvio))
    # orçamentos que não viraram venda, espalhados pelo histórico
    for _ in range(random.choice([0, 0, 0, 1, 1, 2])):
        novo_pedido(cid, rep, favoritos, desconto, random.randint(max(corte, 30), inicio), "CANCELADO")
    if perfil in ("regular", "irregular", "novo", "atrasado"):
        ativos.append((cid, rep, favoritos, desconto))

# orçamentos em aberto: quentes (até 7 dias), mornos (8 a 30) e frios (mais de 30)
for faixa, qtd in (((0, 7), 16), ((8, 30), 15), ((31, 85), 11)):
    for cid, rep, favoritos, desconto in random.sample(ativos, qtd):
        novo_pedido(cid, rep, favoritos, desconto, random.randint(*faixa), "ORCAMENTO", sempre_todos=True)

lote("pedido", "id, cliente_id, representante_id, data_orcamento, status, data_faturamento, "
               "data_cancelamento, motivo_cancelamento, valor_total", pedidos, datas=True)
lote("item_pedido", "id, pedido_id, produto_id, quantidade, preco_unitario", itens)

# saldo inicial de estoque e metas (calculadas no próprio SQL, a partir das vendas geradas)
w("""INSERT INTO dbo.movimento_estoque (produto_id, tipo, quantidade, saldo_apos)
SELECT id, 'INICIAL', estoque, estoque FROM dbo.produto;
GO

/* Metas: 24 meses para trás e o mês que vem. Cada representante recebe a média
   mensal do que vendeu, com 5% de desafio e acompanhando o crescimento da empresa. */
WITH meses AS (
    SELECT 0 AS n UNION ALL SELECT n + 1 FROM meses WHERE n < 24
), base AS (
    SELECT representante_id, SUM(valor_total) / 24.0 AS media
      FROM dbo.pedido WHERE status = 'FATURADO' GROUP BY representante_id
)
INSERT INTO dbo.meta (representante_id, ano, mes, valor)
SELECT b.representante_id, YEAR(x.d), MONTH(x.d),
       ROUND(b.media * 1.05 * (0.87 + 0.26 * (24 - m.n) / 24.0), -2)
  FROM base b
 CROSS JOIN meses m
 CROSS APPLY (SELECT DATEADD(MONTH, 1 - m.n, DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)) AS d) x;
GO

/* Alguns contatos já feitos, para a tela Ação não nascer vazia. */
INSERT INTO dbo.acao_contato (cliente_id, usuario_id, lista, motivo, resultado, observacao, data_contato)
SELECT TOP (6) p.cliente_id, u.id, 'ORCAMENTO',
       N'Orçamento em aberto há ' + CAST(DATEDIFF(DAY, p.data_orcamento, GETDATE()) AS NVARCHAR(10)) + N' dias',
       CASE p.id % 3 WHEN 0 THEN 'VAI_COMPRAR' WHEN 1 THEN 'SEM_RESPOSTA' ELSE 'SEM_INTERESSE' END,
       N'Contato de exemplo gerado na carga inicial', CAST(GETDATE() AS DATE)
  FROM dbo.pedido p
  JOIN dbo.usuario u ON u.representante_id = p.representante_id
 WHERE p.status = 'ORCAMENTO' AND DATEDIFF(DAY, p.data_orcamento, GETDATE()) > 30
 ORDER BY p.id;
GO

SELECT (SELECT COUNT(*) FROM dbo.cliente) AS clientes,
       (SELECT COUNT(*) FROM dbo.produto) AS produtos,
       (SELECT COUNT(*) FROM dbo.pedido) AS pedidos,
       (SELECT COUNT(*) FROM dbo.item_pedido) AS itens,
       (SELECT COUNT(*) FROM dbo.meta) AS metas;
PRINT 'Dados carregados. Execute agora o 03_views_funcoes.sql';
GO""")

sys.stdout.write("﻿" + "\n".join(out) + "\n")
