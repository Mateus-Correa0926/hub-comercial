/* =====================================================================
   HUB COMERCIAL - Script 03: views (4) e funções (3)
   Execute depois do 02_dados.sql.

   VIEWS
     vw_ciclo_cliente      régua do ciclo do cliente (novo, recorrente, atrasado, churn)
     vw_funil_mensal       orçamento -> pedido faturado, mês a mês
     vw_meta_realizado     meta x venda por representante e mês
     vw_curva_abc_produto  curva ABC dos produtos (Pareto), últimos 12 meses

   FUNÇÕES
     fn_dias_uteis         escalar: devolve uma VARIÁVEL (int)
     fn_previsibilidade    devolve uma TABELA (inline)
     fn_lista_acao         devolve uma VARIÁVEL DO TIPO TABELA (multi-instrução)
   ===================================================================== */
USE HubComercial;
GO

/* =====================================================================
   VIEW 1 - vw_ciclo_cliente
   Régua única de cliente:
     compra                    = dia com pedido faturado (pedidos do mesmo dia contam uma vez)
     ciclo                     = MEDIANA dos intervalos, em dias, entre as compras
     compra esperada           = última compra + ciclo
     janela                    = compra esperada ± 7 dias
     Em observação             = 1 compra há menos de 90 dias
     Compra única confirmada   = 1 compra e 90 dias ou mais sem voltar
     Recorrente no prazo       = 2+ compras e a janela ainda não abriu
     Recorrente na janela      = hoje está dentro da janela
     Recorrente atrasado       = passou da janela sem comprar
     Risco de churn            = passou da janela e está há 2,5 ciclos ou mais sem comprar
   ===================================================================== */
CREATE OR ALTER VIEW dbo.vw_ciclo_cliente
AS
WITH compra AS (
    SELECT cliente_id, data_faturamento AS dia, SUM(valor_total) AS valor
      FROM dbo.pedido
     WHERE status = 'FATURADO'
     GROUP BY cliente_id, data_faturamento
), seq AS (
    SELECT cliente_id, dia,
           DATEDIFF(DAY, LAG(dia) OVER (PARTITION BY cliente_id ORDER BY dia), dia) AS intervalo
      FROM compra
), mediana AS (
    SELECT DISTINCT cliente_id,
           PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY intervalo)
               OVER (PARTITION BY cliente_id) AS ciclo
      FROM seq
     WHERE intervalo IS NOT NULL
), resumo AS (
    SELECT cliente_id, COUNT(*) AS compras, MIN(dia) AS primeira_compra,
           MAX(dia) AS ultima_compra, SUM(valor) AS valor_total
      FROM compra
     GROUP BY cliente_id
), base AS (
    SELECT c.id AS cliente_id, c.razao_social, c.fantasia, c.cidade, c.uf, c.telefone,
           c.representante_id, rp.nome AS representante,
           ISNULL(r.compras, 0) AS compras, r.primeira_compra, r.ultima_compra,
           ISNULL(r.valor_total, 0) AS valor_total,
           CAST(ROUND(m.ciclo, 0) AS INT) AS ciclo_dias,
           DATEDIFF(DAY, r.ultima_compra, CAST(GETDATE() AS DATE)) AS dias_sem_comprar,
           DATEADD(DAY, CAST(ROUND(m.ciclo, 0) AS INT), r.ultima_compra) AS compra_esperada
      FROM dbo.cliente c
      JOIN dbo.representante rp ON rp.id = c.representante_id
      LEFT JOIN resumo r ON r.cliente_id = c.id
      LEFT JOIN mediana m ON m.cliente_id = c.id
     WHERE c.ativo = 1
)
SELECT b.cliente_id, b.razao_social, b.fantasia, b.cidade, b.uf, b.telefone,
       b.representante_id, b.representante, b.compras, b.primeira_compra, b.ultima_compra,
       b.valor_total,
       CAST(CASE WHEN b.compras > 0 THEN b.valor_total / b.compras ELSE 0 END AS DECIMAL(14,2)) AS ticket_medio,
       b.ciclo_dias, b.dias_sem_comprar, b.compra_esperada,
       DATEADD(DAY, -7, b.compra_esperada) AS janela_inicio,
       DATEADD(DAY,  7, b.compra_esperada) AS janela_fim,
       CAST(CASE
            WHEN b.compras = 0 THEN N'Sem compra'
            WHEN b.compras = 1 AND b.dias_sem_comprar < 90 THEN N'Em observação'
            WHEN b.compras = 1 THEN N'Compra única confirmada'
            WHEN CAST(GETDATE() AS DATE) < DATEADD(DAY, -7, b.compra_esperada) THEN N'Recorrente no prazo'
            WHEN CAST(GETDATE() AS DATE) <= DATEADD(DAY, 7, b.compra_esperada) THEN N'Recorrente na janela'
            WHEN b.dias_sem_comprar >= 2.5 * b.ciclo_dias THEN N'Risco de churn'
            ELSE N'Recorrente atrasado'
       END AS NVARCHAR(30)) AS situacao
  FROM base b;
GO

/* =====================================================================
   VIEW 2 - vw_funil_mensal
   Acompanha os orçamentos CRIADOS em cada mês (coorte): quantos viraram
   venda, quantos foram cancelados e quantos seguem em aberto.
   ===================================================================== */
CREATE OR ALTER VIEW dbo.vw_funil_mensal
AS
SELECT YEAR(p.data_orcamento)  AS ano,
       MONTH(p.data_orcamento) AS mes,
       p.representante_id,
       r.nome AS representante,
       COUNT(*) AS orcamentos,
       SUM(CASE WHEN p.status = 'FATURADO'  THEN 1 ELSE 0 END) AS faturados,
       SUM(CASE WHEN p.status = 'CANCELADO' THEN 1 ELSE 0 END) AS cancelados,
       SUM(CASE WHEN p.status = 'ORCAMENTO' THEN 1 ELSE 0 END) AS em_aberto,
       SUM(p.valor_total) AS valor_orcado,
       SUM(CASE WHEN p.status = 'FATURADO' THEN p.valor_total ELSE 0 END) AS valor_faturado,
       SUM(CASE WHEN p.status = 'FATURADO'
                THEN DATEDIFF(DAY, p.data_orcamento, p.data_faturamento) ELSE 0 END) AS dias_para_fechar,
       CAST(100.0 * SUM(CASE WHEN p.status = 'FATURADO' THEN 1 ELSE 0 END) / COUNT(*)
            AS DECIMAL(5,1)) AS taxa_conversao
  FROM dbo.pedido p
  JOIN dbo.representante r ON r.id = p.representante_id
 GROUP BY YEAR(p.data_orcamento), MONTH(p.data_orcamento), p.representante_id, r.nome;
GO

/* =====================================================================
   VIEW 3 - vw_meta_realizado
   Meta do mês x venda faturada no mês, por representante.
   ===================================================================== */
CREATE OR ALTER VIEW dbo.vw_meta_realizado
AS
WITH venda AS (
    SELECT representante_id, YEAR(data_faturamento) AS ano, MONTH(data_faturamento) AS mes,
           SUM(valor_total) AS realizado, COUNT(*) AS pedidos,
           COUNT(DISTINCT cliente_id) AS clientes
      FROM dbo.pedido
     WHERE status = 'FATURADO'
     GROUP BY representante_id, YEAR(data_faturamento), MONTH(data_faturamento)
)
SELECT m.representante_id, r.nome AS representante, m.ano, m.mes,
       m.valor AS meta,
       ISNULL(v.realizado, 0) AS realizado,
       ISNULL(v.pedidos, 0)   AS pedidos,
       ISNULL(v.clientes, 0)  AS clientes,
       CAST(CASE WHEN m.valor > 0 THEN 100.0 * ISNULL(v.realizado, 0) / m.valor ELSE 0 END
            AS DECIMAL(7,1)) AS percentual,
       CASE WHEN m.valor > ISNULL(v.realizado, 0) THEN m.valor - ISNULL(v.realizado, 0) ELSE 0 END AS falta
  FROM dbo.meta m
  JOIN dbo.representante r ON r.id = m.representante_id
  LEFT JOIN venda v ON v.representante_id = m.representante_id AND v.ano = m.ano AND v.mes = m.mes;
GO

/* =====================================================================
   VIEW 4 - vw_curva_abc_produto
   Curva ABC (Pareto) dos produtos pela venda dos últimos 12 meses:
   A = produtos que somam os primeiros 80% da venda; B = até 95%; C = o resto.
   ===================================================================== */
CREATE OR ALTER VIEW dbo.vw_curva_abc_produto
AS
WITH venda AS (
    SELECT i.produto_id,
           SUM(i.quantidade) AS quantidade,
           SUM(i.quantidade * i.preco_unitario) AS valor,
           COUNT(DISTINCT p.cliente_id) AS clientes
      FROM dbo.item_pedido i
      JOIN dbo.pedido p ON p.id = i.pedido_id
     WHERE p.status = 'FATURADO'
       AND p.data_faturamento >= DATEADD(MONTH, -12, CAST(GETDATE() AS DATE))
     GROUP BY i.produto_id
), acumulado AS (
    SELECT v.produto_id, v.quantidade, v.valor, v.clientes,
           SUM(v.valor) OVER () AS total,
           SUM(v.valor) OVER (ORDER BY v.valor DESC, v.produto_id
                              ROWS UNBOUNDED PRECEDING) AS acumulado
      FROM venda v
)
SELECT pr.id AS produto_id, pr.sku, pr.descricao, c.nome AS categoria,
       a.quantidade, a.valor, a.clientes,
       CAST(100.0 * a.valor / a.total AS DECIMAL(5,2))     AS participacao,
       CAST(100.0 * a.acumulado / a.total AS DECIMAL(5,2)) AS acumulado_pct,
       CASE WHEN (a.acumulado - a.valor) / a.total < 0.80 THEN 'A'
            WHEN (a.acumulado - a.valor) / a.total < 0.95 THEN 'B'
            ELSE 'C' END AS classe,
       pr.estoque, pr.estoque_minimo
  FROM acumulado a
  JOIN dbo.produto pr ON pr.id = a.produto_id
  JOIN dbo.categoria c ON c.id = pr.categoria_id;
GO

/* =====================================================================
   FUNÇÃO 1 (escalar, devolve uma variável) - fn_dias_uteis
   Conta os dias de segunda a sexta entre duas datas, incluindo as duas.
   Usada na projeção da meta: venda até hoje ÷ dias úteis passados × dias
   úteis do mês.
   ===================================================================== */
CREATE OR ALTER FUNCTION dbo.fn_dias_uteis (@inicio DATE, @fim DATE)
RETURNS INT
AS
BEGIN
    DECLARE @dias INT = 0, @d DATE = @inicio;
    IF @inicio IS NULL OR @fim IS NULL RETURN 0;
    WHILE @d <= @fim
    BEGIN
        -- 01/01/1900 foi uma segunda-feira: resto 0 a 4 = segunda a sexta
        IF DATEDIFF(DAY, '19000101', @d) % 7 < 5 SET @dias += 1;
        SET @d = DATEADD(DAY, 1, @d);
    END
    RETURN @dias;
END;
GO

/* =====================================================================
   FUNÇÃO 2 (devolve uma tabela, inline) - fn_previsibilidade
   Previsão de recompra por par CLIENTE x PRODUTO.
     compra       = cliente + produto + dia (pedidos do mesmo dia somam)
     intervalo    = mediana dos dias entre compras; CV = desvio ÷ média
     lote         = mediana da quantidade por compra; CV do lote
     evidência    FORTE    6+ compras, CV do intervalo <= 0,60, CV do lote <= 0,50
                           e cliente comprou algo nos últimos 180 dias
                  MODERADA 4+ compras, CV do intervalo <= 0,90, cliente ativo em 365 dias
                  FRACA    a partir de 3 compras
     próxima      = última compra + intervalo mediano, com faixa de ± 1 desvio
     situação     NO PRAZO / NA JANELA / ATRASADA / PARADA (5+ compras e parada
                  há mais de 2,5 intervalos ou 60 dias, o que for maior)
     ação         SOB PEDIDO / PROGRAMAR / ACORDO / ESTOQUE POR COBERTURA
   @representante_id NULL = todos.
   ===================================================================== */
CREATE OR ALTER FUNCTION dbo.fn_previsibilidade (@representante_id INT)
RETURNS TABLE
AS
RETURN
WITH compra AS (
    SELECT p.cliente_id, i.produto_id, p.data_faturamento AS dia,
           SUM(i.quantidade) AS qtd,
           SUM(i.quantidade * i.preco_unitario) AS valor
      FROM dbo.pedido p
      JOIN dbo.item_pedido i ON i.pedido_id = p.id
      JOIN dbo.cliente c ON c.id = p.cliente_id
     WHERE p.status = 'FATURADO'
       AND (@representante_id IS NULL OR c.representante_id = @representante_id)
     GROUP BY p.cliente_id, i.produto_id, p.data_faturamento
), seq AS (
    SELECT cliente_id, produto_id, dia, qtd, valor,
           DATEDIFF(DAY, LAG(dia) OVER (PARTITION BY cliente_id, produto_id ORDER BY dia), dia) AS intervalo
      FROM compra
), mediana AS (
    SELECT DISTINCT cliente_id, produto_id,
           PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY intervalo)
               OVER (PARTITION BY cliente_id, produto_id) AS intervalo_mediano,
           PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY qtd)
               OVER (PARTITION BY cliente_id, produto_id) AS lote_mediano
      FROM seq
), estat AS (
    SELECT cliente_id, produto_id,
           COUNT(*) AS compras, MIN(dia) AS primeira_compra, MAX(dia) AS ultima_compra,
           SUM(valor) AS valor_total,
           AVG(CAST(intervalo AS FLOAT)) AS intervalo_medio,
           STDEV(intervalo) AS intervalo_desvio,
           AVG(CAST(qtd AS FLOAT)) AS lote_medio,
           STDEV(qtd) AS lote_desvio
      FROM seq
     GROUP BY cliente_id, produto_id
    HAVING COUNT(*) >= 3
), cliente_ativo AS (
    SELECT cliente_id, MAX(data_faturamento) AS ultima_do_cliente
      FROM dbo.pedido WHERE status = 'FATURADO' GROUP BY cliente_id
), calc AS (
    SELECT e.cliente_id, e.produto_id, e.compras, e.primeira_compra, e.ultima_compra, e.valor_total,
           e.intervalo_medio, e.intervalo_desvio, m.intervalo_mediano, m.lote_mediano,
           e.intervalo_desvio / NULLIF(e.intervalo_medio, 0) AS cv_intervalo,
           e.lote_desvio / NULLIF(e.lote_medio, 0) AS cv_lote,
           DATEDIFF(DAY, e.ultima_compra, CAST(GETDATE() AS DATE)) AS dias_parado,
           DATEDIFF(DAY, a.ultima_do_cliente, CAST(GETDATE() AS DATE)) AS dias_cliente,
           DATEADD(DAY, CAST(ROUND(m.intervalo_mediano, 0) AS INT), e.ultima_compra) AS proxima_compra,
           CAST(ROUND(CASE WHEN e.intervalo_desvio < 3 THEN 3 ELSE e.intervalo_desvio END, 0) AS INT) AS raio
      FROM estat e
      JOIN mediana m ON m.cliente_id = e.cliente_id AND m.produto_id = e.produto_id
      JOIN cliente_ativo a ON a.cliente_id = e.cliente_id
), classe AS (
    SELECT k.*,
           CASE WHEN k.compras >= 6 AND k.cv_intervalo <= 0.60 AND k.cv_lote <= 0.50
                     AND k.dias_cliente <= 180 THEN 'FORTE'
                WHEN k.compras >= 4 AND k.cv_intervalo <= 0.90 AND k.dias_cliente <= 365 THEN 'MODERADA'
                ELSE 'FRACA' END AS evidencia
      FROM calc k
)
SELECT c.id AS cliente_id, c.razao_social AS cliente, c.cidade, c.uf,
       c.representante_id, r.nome AS representante,
       pr.id AS produto_id, pr.sku, pr.descricao AS produto,
       k.compras, k.primeira_compra, k.ultima_compra, k.dias_parado,
       CAST(ROUND(k.intervalo_mediano, 0) AS INT) AS intervalo_dias,
       CAST(k.cv_intervalo AS DECIMAL(6,2)) AS cv_intervalo,
       CAST(ROUND(k.lote_mediano, 0) AS INT) AS lote,
       CAST(k.cv_lote AS DECIMAL(6,2)) AS cv_lote,
       k.evidencia,
       k.proxima_compra,
       DATEADD(DAY, -k.raio, k.proxima_compra) AS faixa_inicio,
       DATEADD(DAY,  k.raio, k.proxima_compra) AS faixa_fim,
       CAST(k.lote_mediano * pr.preco AS DECIMAL(14,2)) AS valor_lote,
       CAST(k.valor_total AS DECIMAL(14,2)) AS valor_total,
       pr.estoque,
       CASE WHEN k.compras >= 5 AND k.dias_parado >
                 IIF(2.5 * k.intervalo_medio > 60, 2.5 * k.intervalo_medio, 60) THEN 'PARADA'
            WHEN CAST(GETDATE() AS DATE) > DATEADD(DAY, k.raio, k.proxima_compra) THEN 'ATRASADA'
            WHEN CAST(GETDATE() AS DATE) >= DATEADD(DAY, -k.raio, k.proxima_compra) THEN 'NA JANELA'
            ELSE 'NO PRAZO' END AS situacao,
       CASE WHEN k.evidencia = 'FRACA' OR k.dias_cliente > 365 THEN 'SOB PEDIDO'
            WHEN k.cv_intervalo <= 0.60 AND k.cv_lote <= 0.40 THEN 'PROGRAMAR'
            WHEN k.cv_lote <= 0.40 AND k.lote_mediano * pr.preco >= 3000 THEN 'ACORDO'
            ELSE 'ESTOQUE POR COBERTURA' END AS acao
  FROM classe k
  JOIN dbo.cliente c ON c.id = k.cliente_id
  JOIN dbo.representante r ON r.id = c.representante_id
  JOIN dbo.produto pr ON pr.id = k.produto_id;
GO

/* =====================================================================
   FUNÇÃO 3 (devolve uma variável do tipo tabela) - fn_lista_acao
   Lista de contato ativo: quem a equipe deve procurar HOJE e por quê.
   Junta duas origens na mesma tabela:
     ORCAMENTO  orçamentos em aberto na janela (quente até 7 dias, morno de
                8 a 30, frio acima de 30), um por cliente
     CICLO      clientes recorrentes atrasados (sem risco de churn) e os que
                estão na janela de compra agora
   Depois marca quem já recebeu contato (orçamento: contato a partir do
   orçamento mais recente; ciclo: contato nos últimos 30 dias).
   @meses: janela de 3, 6 ou 9 meses (padrão 6). Nunca uma data fechada.
   ===================================================================== */
CREATE OR ALTER FUNCTION dbo.fn_lista_acao (@representante_id INT, @meses INT)
RETURNS @lista TABLE (
    lista             VARCHAR(10)   NOT NULL,
    prioridade        INT           NOT NULL,
    cliente_id        INT           NOT NULL,
    cliente           NVARCHAR(160) NOT NULL,
    cidade            NVARCHAR(90)  NULL,
    telefone          VARCHAR(20)   NULL,
    representante_id  INT           NOT NULL,
    representante     NVARCHAR(120) NOT NULL,
    situacao          NVARCHAR(30)  NOT NULL,
    motivo            NVARCHAR(300) NOT NULL,
    valor_referencia  DECIMAL(14,2) NULL,
    data_referencia   DATE          NULL,
    dias              INT           NULL,
    contato_id        INT           NULL,
    contato_data      DATE          NULL,
    contato_resultado VARCHAR(15)   NULL
)
AS
BEGIN
    DECLARE @hoje DATE = CAST(GETDATE() AS DATE);
    IF @meses IS NULL OR @meses NOT IN (3, 6, 9) SET @meses = 6;
    DECLARE @inicio DATE = DATEADD(MONTH, -@meses, @hoje);

    /* 1) orçamentos em aberto, agrupados por cliente */
    INSERT INTO @lista (lista, prioridade, cliente_id, cliente, cidade, telefone, representante_id,
                        representante, situacao, motivo, valor_referencia, data_referencia, dias)
    SELECT 'ORCAMENTO',
           CASE WHEN MIN(x.dias) <= 7 THEN 1 WHEN MIN(x.dias) <= 30 THEN 2 ELSE 3 END,
           c.id, c.razao_social, c.cidade + N'/' + c.uf, c.telefone, c.representante_id, r.nome,
           CASE WHEN MIN(x.dias) <= 7 THEN N'Quente' WHEN MIN(x.dias) <= 30 THEN N'Morno' ELSE N'Frio' END,
           CONCAT(COUNT(*), N' orçamento(s) em aberto; o mais recente há ', MIN(x.dias), N' dia(s). ',
                  CASE WHEN MIN(x.dias) <= 7  THEN N'Quase toda venda fecha na primeira semana: ligue agora.'
                       WHEN MIN(x.dias) <= 30 THEN N'Passou da primeira semana: veja o que falta para fechar.'
                       ELSE N'Mais de 30 dias parado: descubra o motivo e renegocie ou encerre.' END),
           SUM(p.valor_total), MAX(p.data_orcamento), MIN(x.dias)
      FROM dbo.pedido p
      JOIN dbo.cliente c ON c.id = p.cliente_id
      JOIN dbo.representante r ON r.id = c.representante_id
     CROSS APPLY (SELECT DATEDIFF(DAY, p.data_orcamento, @hoje) AS dias) x
     WHERE p.status = 'ORCAMENTO'
       AND p.data_orcamento >= @inicio
       AND (@representante_id IS NULL OR c.representante_id = @representante_id)
     GROUP BY c.id, c.razao_social, c.cidade, c.uf, c.telefone, c.representante_id, r.nome;

    /* 2) ciclo: atrasados (ainda recuperáveis) e na janela agora */
    INSERT INTO @lista (lista, prioridade, cliente_id, cliente, cidade, telefone, representante_id,
                        representante, situacao, motivo, valor_referencia, data_referencia, dias)
    SELECT 'CICLO',
           CASE WHEN v.situacao = N'Recorrente atrasado' THEN 1 ELSE 2 END,
           v.cliente_id, v.razao_social, v.cidade + N'/' + v.uf, v.telefone, v.representante_id,
           v.representante, v.situacao,
           CASE WHEN v.situacao = N'Recorrente atrasado'
                THEN CONCAT(N'Costuma comprar a cada ', v.ciclo_dias, N' dias e está há ', v.dias_sem_comprar,
                            N' dias sem comprar. A compra era esperada em ',
                            CONVERT(NVARCHAR(10), v.compra_esperada, 103),
                            N'. Ligue antes que vire risco de perda.')
                ELSE CONCAT(N'Está na janela de compra: costuma comprar a cada ', v.ciclo_dias,
                            N' dias e a próxima compra é esperada em ',
                            CONVERT(NVARCHAR(10), v.compra_esperada, 103),
                            N'. Ofereça a reposição antes do concorrente.') END,
           v.ticket_medio, v.compra_esperada, v.dias_sem_comprar
      FROM dbo.vw_ciclo_cliente v
     WHERE v.situacao IN (N'Recorrente atrasado', N'Recorrente na janela')
       AND v.compra_esperada >= @inicio
       AND (@representante_id IS NULL OR v.representante_id = @representante_id);

    /* 3) quem já recebeu contato sai do topo da lista */
    UPDATE l
       SET contato_id = a.id, contato_data = a.data_contato, contato_resultado = a.resultado
      FROM @lista l
     CROSS APPLY (SELECT TOP (1) ac.id, ac.data_contato, ac.resultado
                    FROM dbo.acao_contato ac
                   WHERE ac.cliente_id = l.cliente_id
                     AND ac.lista = l.lista
                     AND (   (l.lista = 'CICLO'     AND ac.data_contato >= DATEADD(DAY, -30, @hoje))
                          OR (l.lista = 'ORCAMENTO' AND ac.data_contato >= l.data_referencia))
                   ORDER BY ac.data_contato DESC, ac.id DESC) a;

    RETURN;
END;
GO

PRINT 'Views e funções criadas. Execute agora o 04_procedures_triggers.sql';
GO
