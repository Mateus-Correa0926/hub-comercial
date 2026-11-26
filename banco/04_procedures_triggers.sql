/* =====================================================================
   HUB COMERCIAL - Script 04: procedures (4) e triggers (3)
   Execute depois do 03_views_funcoes.sql.

   PROCEDURES (todas chamadas pelo sistema Java, todas com transação)
     sp_faturar_pedido       orçamento -> venda (confere estoque)
     sp_cancelar_pedido      cancela orçamento ou venda, com motivo
     sp_registrar_contato    grava o contato da tela Ação com o motivo do dia
     sp_distribuir_carteira  passa os clientes de um representante para a equipe

   TRIGGERS (disparadas por operações feitas no sistema Java)
     trg_item_pedido_total   mantém pedido.valor_total e protege pedido fechado
     trg_pedido_estoque      baixa/devolve estoque quando o status muda
     trg_cliente_auditoria   registra inclusão, alteração e exclusão de clientes
   ===================================================================== */
USE HubComercial;
GO

/* =====================================================================
   TRIGGER 1 - trg_item_pedido_total
   Disparo: INSERT, UPDATE ou DELETE em item_pedido (tela do pedido).
   - impede mexer nos itens de pedido que não é mais orçamento;
   - recalcula o valor total do pedido.
   ===================================================================== */
CREATE OR ALTER TRIGGER dbo.trg_item_pedido_total
ON dbo.item_pedido
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1
                 FROM dbo.pedido p
                WHERE p.status <> 'ORCAMENTO'
                  AND p.id IN (SELECT pedido_id FROM inserted
                               UNION
                               SELECT pedido_id FROM deleted))
        THROW 50020, N'Só é possível alterar os itens de um orçamento em aberto.', 1;

    UPDATE p
       SET valor_total = ISNULL((SELECT SUM(i.quantidade * i.preco_unitario)
                                   FROM dbo.item_pedido i
                                  WHERE i.pedido_id = p.id), 0)
      FROM dbo.pedido p
     WHERE p.id IN (SELECT pedido_id FROM inserted
                    UNION
                    SELECT pedido_id FROM deleted);
END;
GO

/* =====================================================================
   TRIGGER 2 - trg_pedido_estoque
   Disparo: UPDATE em pedido quando o status muda (procedures de faturar e
   cancelar).
   - virou FATURADO: baixa o estoque de cada item e registra a SAIDA;
   - deixou de ser FATURADO: devolve o estoque e registra a ENTRADA.
   ===================================================================== */
CREATE OR ALTER TRIGGER dbo.trg_pedido_estoque
ON dbo.pedido
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF NOT UPDATE(status) RETURN;

    DECLARE @mov TABLE (produto_id INT, pedido_id INT, quantidade INT, sinal INT);

    INSERT INTO @mov (produto_id, pedido_id, quantidade, sinal)
    SELECT i.produto_id, i.pedido_id, i.quantidade,
           CASE WHEN n.status = 'FATURADO' THEN -1 ELSE 1 END
      FROM inserted n
      JOIN deleted o ON o.id = n.id
      JOIN dbo.item_pedido i ON i.pedido_id = n.id
     WHERE (n.status = 'FATURADO' AND o.status <> 'FATURADO')
        OR (o.status = 'FATURADO' AND n.status <> 'FATURADO');

    IF NOT EXISTS (SELECT 1 FROM @mov) RETURN;

    IF EXISTS (SELECT 1
                 FROM dbo.produto pr
                 JOIN (SELECT produto_id, SUM(quantidade * sinal) AS delta
                         FROM @mov GROUP BY produto_id) m ON m.produto_id = pr.id
                WHERE pr.estoque + m.delta < 0)
        THROW 50021, N'Estoque insuficiente para faturar o pedido.', 1;

    UPDATE pr
       SET estoque = pr.estoque + m.delta
      FROM dbo.produto pr
      JOIN (SELECT produto_id, SUM(quantidade * sinal) AS delta
              FROM @mov GROUP BY produto_id) m ON m.produto_id = pr.id;

    INSERT INTO dbo.movimento_estoque (produto_id, pedido_id, tipo, quantidade, saldo_apos)
    SELECT m.produto_id, m.pedido_id,
           CASE WHEN m.sinal = -1 THEN 'SAIDA' ELSE 'ENTRADA' END,
           m.quantidade, pr.estoque
      FROM @mov m
      JOIN dbo.produto pr ON pr.id = m.produto_id;
END;
GO

/* =====================================================================
   TRIGGER 3 - trg_cliente_auditoria
   Disparo: INSERT, UPDATE ou DELETE em cliente (cadastro de clientes e
   distribuição de carteira). Grava o que mudou em log_auditoria.
   ===================================================================== */
CREATE OR ALTER TRIGGER dbo.trg_cliente_auditoria
ON dbo.cliente
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.log_auditoria (tabela, operacao, registro_id, detalhe)
    SELECT 'cliente', 'INSERT', n.id, CONCAT(N'Cliente cadastrado: ', n.razao_social)
      FROM inserted n
     WHERE NOT EXISTS (SELECT 1 FROM deleted o WHERE o.id = n.id);

    INSERT INTO dbo.log_auditoria (tabela, operacao, registro_id, detalhe)
    SELECT 'cliente', 'DELETE', o.id, CONCAT(N'Cliente excluído: ', o.razao_social)
      FROM deleted o
     WHERE NOT EXISTS (SELECT 1 FROM inserted n WHERE n.id = o.id);

    INSERT INTO dbo.log_auditoria (tabela, operacao, registro_id, detalhe)
    SELECT 'cliente', 'UPDATE', n.id,
           CONCAT(n.razao_social, N': ',
                  CASE WHEN o.representante_id <> n.representante_id
                       THEN CONCAT(N'carteira de ', ra.nome, N' para ', rn.nome, N'; ') END,
                  CASE WHEN o.ativo <> n.ativo
                       THEN IIF(n.ativo = 1, N'reativado; ', N'inativado; ') END,
                  CASE WHEN o.razao_social <> n.razao_social
                       THEN CONCAT(N'razão social era ', o.razao_social, N'; ') END,
                  CASE WHEN o.representante_id = n.representante_id AND o.ativo = n.ativo
                            AND o.razao_social = n.razao_social
                       THEN N'dados de cadastro alterados' END)
      FROM inserted n
      JOIN deleted o ON o.id = n.id
      JOIN dbo.representante ra ON ra.id = o.representante_id
      JOIN dbo.representante rn ON rn.id = n.representante_id;
END;
GO

/* =====================================================================
   PROCEDURE 1 - sp_faturar_pedido
   Transforma um orçamento em venda. Confere se é orçamento, se tem itens
   e se há estoque de todos os itens. A baixa do estoque é feita pela
   trigger trg_pedido_estoque, dentro da mesma transação.
   ===================================================================== */
CREATE OR ALTER PROCEDURE dbo.sp_faturar_pedido
    @pedido_id        INT,
    @data_faturamento DATE = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @status VARCHAR(10), @data_orcamento DATE, @falta NVARCHAR(1000), @msg NVARCHAR(1200);
    SET @data_faturamento = ISNULL(@data_faturamento, CAST(GETDATE() AS DATE));

    BEGIN TRY
        BEGIN TRANSACTION;

        SELECT @status = status, @data_orcamento = data_orcamento
          FROM dbo.pedido WITH (UPDLOCK, ROWLOCK)
         WHERE id = @pedido_id;

        IF @status IS NULL
            THROW 50001, N'Pedido não encontrado.', 1;
        IF @status <> 'ORCAMENTO'
            THROW 50002, N'Só um orçamento em aberto pode ser faturado.', 1;
        IF NOT EXISTS (SELECT 1 FROM dbo.item_pedido WHERE pedido_id = @pedido_id)
            THROW 50003, N'O orçamento não tem itens.', 1;
        IF @data_faturamento < @data_orcamento
            THROW 50004, N'A data de faturamento não pode ser anterior à do orçamento.', 1;

        SELECT @falta = STRING_AGG(CONCAT(pr.descricao, N' (pedido ', i.quantidade,
                                          N', estoque ', pr.estoque, N')'), N'; ')
          FROM dbo.item_pedido i
          JOIN dbo.produto pr ON pr.id = i.produto_id
         WHERE i.pedido_id = @pedido_id AND i.quantidade > pr.estoque;

        IF @falta IS NOT NULL
        BEGIN
            SET @msg = CONCAT(N'Estoque insuficiente: ', @falta);
            THROW 50005, @msg, 1;
        END

        UPDATE dbo.pedido
           SET status = 'FATURADO', data_faturamento = @data_faturamento
         WHERE id = @pedido_id;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

/* =====================================================================
   PROCEDURE 2 - sp_cancelar_pedido
   Cancela um orçamento ou uma venda, sempre com motivo. Se era venda, a
   trigger devolve o estoque.
   ===================================================================== */
CREATE OR ALTER PROCEDURE dbo.sp_cancelar_pedido
    @pedido_id INT,
    @motivo    NVARCHAR(200)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @status VARCHAR(10);

    BEGIN TRY
        BEGIN TRANSACTION;

        SELECT @status = status
          FROM dbo.pedido WITH (UPDLOCK, ROWLOCK)
         WHERE id = @pedido_id;

        IF @status IS NULL
            THROW 50001, N'Pedido não encontrado.', 1;
        IF @status = 'CANCELADO'
            THROW 50006, N'O pedido já está cancelado.', 1;
        IF @motivo IS NULL OR LTRIM(RTRIM(@motivo)) = N''
            THROW 50007, N'Informe o motivo do cancelamento.', 1;

        UPDATE dbo.pedido
           SET status = 'CANCELADO',
               data_faturamento = NULL,
               data_cancelamento = CAST(GETDATE() AS DATE),
               motivo_cancelamento = LTRIM(RTRIM(@motivo))
         WHERE id = @pedido_id;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

/* =====================================================================
   PROCEDURE 3 - sp_registrar_contato
   Grava o contato feito pela equipe na tela Ação. O motivo não é digitado:
   a procedure busca na fn_lista_acao o motivo pelo qual o cliente está na
   lista hoje, para o registro mostrar por que a ligação foi feita.
   Um representante só registra contato de cliente da própria carteira.
   ===================================================================== */
CREATE OR ALTER PROCEDURE dbo.sp_registrar_contato
    @cliente_id INT,
    @usuario_id INT,
    @lista      VARCHAR(10),
    @resultado  VARCHAR(15),
    @observacao NVARCHAR(300) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @perfil VARCHAR(10), @rep_usuario INT, @rep_cliente INT, @motivo NVARCHAR(300);

    BEGIN TRY
        BEGIN TRANSACTION;

        SELECT @perfil = perfil, @rep_usuario = representante_id
          FROM dbo.usuario WHERE id = @usuario_id AND ativo = 1;
        IF @perfil IS NULL
            THROW 50010, N'Usuário não encontrado ou inativo.', 1;

        SELECT @rep_cliente = representante_id FROM dbo.cliente WHERE id = @cliente_id;
        IF @rep_cliente IS NULL
            THROW 50011, N'Cliente não encontrado.', 1;

        IF @perfil = 'RCA' AND ISNULL(@rep_usuario, 0) <> @rep_cliente
            THROW 50012, N'Este cliente é da carteira de outro representante.', 1;

        SELECT TOP (1) @motivo = motivo
          FROM dbo.fn_lista_acao(@rep_cliente, 9)
         WHERE cliente_id = @cliente_id AND lista = @lista;

        SET @motivo = ISNULL(@motivo, N'Contato registrado fora da lista de ação.');

        -- um contato por cliente, lista e dia: o mais novo substitui o anterior
        DELETE FROM dbo.acao_contato
         WHERE cliente_id = @cliente_id AND lista = @lista
           AND data_contato = CAST(GETDATE() AS DATE);

        INSERT INTO dbo.acao_contato (cliente_id, usuario_id, lista, motivo, resultado, observacao)
        VALUES (@cliente_id, @usuario_id, @lista, @motivo, @resultado, NULLIF(LTRIM(RTRIM(@observacao)), N''));

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

/* =====================================================================
   PROCEDURE 4 - sp_distribuir_carteira
   Usada quando um representante sai ou se afasta: passa os clientes dele
   para outro representante ou, se @destino_id for NULL, divide entre os
   representantes ativos. A divisão ordena os clientes pelo faturamento
   dos últimos 12 meses e entrega um para cada um, em rodízio, para que
   ninguém fique só com os maiores. Orçamentos em aberto acompanham o
   cliente. Devolve a quantidade de clientes movidos.
   ===================================================================== */
CREATE OR ALTER PROCEDURE dbo.sp_distribuir_carteira
    @origem_id       INT,
    @destino_id      INT = NULL,
    @inativar_origem BIT = 0
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @destinos TABLE (posicao INT IDENTITY(0,1), representante_id INT);
    DECLARE @plano TABLE (cliente_id INT PRIMARY KEY, novo_representante_id INT);
    DECLARE @n INT, @movidos INT = 0, @nome_origem NVARCHAR(120);

    BEGIN TRY
        BEGIN TRANSACTION;

        SELECT @nome_origem = nome FROM dbo.representante WHERE id = @origem_id;
        IF @nome_origem IS NULL
            THROW 50030, N'Representante de origem não encontrado.', 1;

        IF @destino_id IS NOT NULL
        BEGIN
            IF @destino_id = @origem_id
                THROW 50031, N'Origem e destino são o mesmo representante.', 1;
            IF NOT EXISTS (SELECT 1 FROM dbo.representante WHERE id = @destino_id AND ativo = 1)
                THROW 50032, N'Representante de destino não encontrado ou inativo.', 1;
            INSERT INTO @destinos (representante_id) VALUES (@destino_id);
        END
        ELSE
            INSERT INTO @destinos (representante_id)
            SELECT id FROM dbo.representante
             WHERE ativo = 1 AND id <> @origem_id
             ORDER BY id;

        SELECT @n = COUNT(*) FROM @destinos;
        IF @n = 0
            THROW 50033, N'Não há representante ativo para receber a carteira.', 1;

        INSERT INTO @plano (cliente_id, novo_representante_id)
        SELECT x.cliente_id, d.representante_id
          FROM (SELECT c.id AS cliente_id,
                       ROW_NUMBER() OVER (ORDER BY ISNULL(v.valor, 0) DESC, c.id) - 1 AS ordem
                  FROM dbo.cliente c
                  LEFT JOIN (SELECT cliente_id, SUM(valor_total) AS valor
                               FROM dbo.pedido
                              WHERE status = 'FATURADO'
                                AND data_faturamento >= DATEADD(MONTH, -12, CAST(GETDATE() AS DATE))
                              GROUP BY cliente_id) v ON v.cliente_id = c.id
                 WHERE c.representante_id = @origem_id) x
          JOIN @destinos d ON d.posicao = x.ordem % @n;

        UPDATE c
           SET representante_id = p.novo_representante_id
          FROM dbo.cliente c
          JOIN @plano p ON p.cliente_id = c.id;          -- dispara trg_cliente_auditoria
        SET @movidos = @@ROWCOUNT;

        UPDATE pe
           SET representante_id = p.novo_representante_id
          FROM dbo.pedido pe
          JOIN @plano p ON p.cliente_id = pe.cliente_id
         WHERE pe.status = 'ORCAMENTO';

        IF @inativar_origem = 1
            UPDATE dbo.representante SET ativo = 0 WHERE id = @origem_id;

        INSERT INTO dbo.log_auditoria (tabela, operacao, registro_id, detalhe)
        VALUES ('representante', 'CARTEIRA', @origem_id,
                CONCAT(N'Carteira de ', @nome_origem, N' distribuída: ', @movidos,
                       N' cliente(s) para ', @n, N' representante(s)',
                       IIF(@inativar_origem = 1, N'; representante inativado', N'')));

        COMMIT TRANSACTION;
        SELECT @movidos AS clientes_movidos;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

PRINT 'Procedures e triggers criadas. Execute agora o 05_seguranca_backup.sql';
GO
