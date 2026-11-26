/* =====================================================================
   HUB COMERCIAL - Projeto de Extensão (Fatec Rio Preto, INFO 4P 2026.2)
   Script 01: criação do banco e das tabelas
   Banco: SQL Server (2017 ou mais novo, inclusive Express)
   Ordem de execução: 01_tabelas -> 02_dados -> 03_views_funcoes
                      -> 04_procedures_triggers -> 05_seguranca_backup
   Pode ser executado de novo: apaga e recria tudo.
   ===================================================================== */

IF DB_ID(N'HubComercial') IS NULL
    CREATE DATABASE HubComercial;
GO

USE HubComercial;
GO

/* ---------- limpeza (ordem inversa das dependências) ---------- */
DROP VIEW IF EXISTS dbo.vw_ciclo_cliente, dbo.vw_funil_mensal,
                    dbo.vw_meta_realizado, dbo.vw_curva_abc_produto;
DROP FUNCTION IF EXISTS dbo.fn_lista_acao, dbo.fn_previsibilidade, dbo.fn_dias_uteis;
DROP PROCEDURE IF EXISTS dbo.sp_faturar_pedido, dbo.sp_cancelar_pedido,
                         dbo.sp_registrar_contato, dbo.sp_distribuir_carteira;
DROP TABLE IF EXISTS dbo.log_auditoria, dbo.movimento_estoque, dbo.acao_contato,
                     dbo.meta, dbo.item_pedido, dbo.pedido, dbo.produto,
                     dbo.categoria, dbo.cliente, dbo.usuario, dbo.representante;
GO

/* ---------- 1. representante: quem vende (RCA) ---------- */
CREATE TABLE dbo.representante (
    id        INT IDENTITY(1,1) NOT NULL,
    nome      NVARCHAR(120) NOT NULL,
    email     VARCHAR(160)  NULL,
    telefone  VARCHAR(20)   NULL,
    ativo     BIT NOT NULL CONSTRAINT df_representante_ativo DEFAULT 1,
    CONSTRAINT pk_representante PRIMARY KEY (id),
    CONSTRAINT uq_representante_nome UNIQUE (nome)
);

/* ---------- 2. usuario: quem entra no sistema ---------- */
CREATE TABLE dbo.usuario (
    id               INT IDENTITY(1,1) NOT NULL,
    nome             NVARCHAR(120) NOT NULL,
    email            VARCHAR(160)  NOT NULL,
    login            VARCHAR(40)   NOT NULL,
    senha_hash       VARCHAR(100)  NOT NULL,          -- BCrypt, nunca a senha pura
    lembrete_senha   NVARCHAR(160) NULL,              -- dica que o próprio usuário escreve
    perfil           VARCHAR(10)   NOT NULL,          -- GESTOR vê tudo; RCA vê só a carteira dele
    representante_id INT NULL,
    ativo            BIT NOT NULL CONSTRAINT df_usuario_ativo DEFAULT 1,
    criado_em        DATETIME2(0) NOT NULL CONSTRAINT df_usuario_criado DEFAULT SYSDATETIME(),
    CONSTRAINT pk_usuario PRIMARY KEY (id),
    CONSTRAINT uq_usuario_login UNIQUE (login),
    CONSTRAINT uq_usuario_email UNIQUE (email),
    CONSTRAINT ck_usuario_perfil CHECK (perfil IN ('GESTOR','RCA')),
    CONSTRAINT fk_usuario_representante FOREIGN KEY (representante_id)
        REFERENCES dbo.representante (id)
);

/* ---------- 3. cliente ---------- */
CREATE TABLE dbo.cliente (
    id               INT IDENTITY(1,1) NOT NULL,
    razao_social     NVARCHAR(160) NOT NULL,
    fantasia         NVARCHAR(120) NULL,
    cnpj             CHAR(14)      NOT NULL,
    cidade           NVARCHAR(80)  NOT NULL,
    uf               CHAR(2)       NOT NULL,
    telefone         VARCHAR(20)   NULL,
    email            VARCHAR(160)  NULL,
    representante_id INT NOT NULL,                    -- carteira: de quem é o cliente
    ativo            BIT NOT NULL CONSTRAINT df_cliente_ativo DEFAULT 1,
    criado_em        DATETIME2(0) NOT NULL CONSTRAINT df_cliente_criado DEFAULT SYSDATETIME(),
    CONSTRAINT pk_cliente PRIMARY KEY (id),
    CONSTRAINT uq_cliente_cnpj UNIQUE (cnpj),
    CONSTRAINT ck_cliente_cnpj CHECK (cnpj NOT LIKE '%[^0-9]%'),
    CONSTRAINT fk_cliente_representante FOREIGN KEY (representante_id)
        REFERENCES dbo.representante (id)
);
CREATE INDEX ix_cliente_representante ON dbo.cliente (representante_id);

/* ---------- 4. categoria ---------- */
CREATE TABLE dbo.categoria (
    id   INT IDENTITY(1,1) NOT NULL,
    nome NVARCHAR(80) NOT NULL,
    CONSTRAINT pk_categoria PRIMARY KEY (id),
    CONSTRAINT uq_categoria_nome UNIQUE (nome)
);

/* ---------- 5. produto ---------- */
CREATE TABLE dbo.produto (
    id             INT IDENTITY(1,1) NOT NULL,
    sku            VARCHAR(20)   NOT NULL,
    descricao      NVARCHAR(160) NOT NULL,
    categoria_id   INT NOT NULL,
    preco          DECIMAL(12,2) NOT NULL,
    estoque        INT NOT NULL CONSTRAINT df_produto_estoque DEFAULT 0,
    estoque_minimo INT NOT NULL CONSTRAINT df_produto_minimo DEFAULT 0,
    ativo          BIT NOT NULL CONSTRAINT df_produto_ativo DEFAULT 1,
    CONSTRAINT pk_produto PRIMARY KEY (id),
    CONSTRAINT uq_produto_sku UNIQUE (sku),
    CONSTRAINT ck_produto_preco CHECK (preco >= 0),
    CONSTRAINT ck_produto_estoque CHECK (estoque >= 0 AND estoque_minimo >= 0),
    CONSTRAINT fk_produto_categoria FOREIGN KEY (categoria_id)
        REFERENCES dbo.categoria (id)
);

/* ---------- 6. pedido: nasce como orçamento e vira venda ao faturar ---------- */
CREATE TABLE dbo.pedido (
    id                  INT IDENTITY(1,1) NOT NULL,
    cliente_id          INT NOT NULL,
    representante_id    INT NOT NULL,
    data_orcamento      DATE NOT NULL CONSTRAINT df_pedido_data DEFAULT CAST(GETDATE() AS DATE),
    status              VARCHAR(10) NOT NULL CONSTRAINT df_pedido_status DEFAULT 'ORCAMENTO',
    data_faturamento    DATE NULL,
    data_cancelamento   DATE NULL,
    motivo_cancelamento NVARCHAR(200) NULL,
    valor_total         DECIMAL(14,2) NOT NULL CONSTRAINT df_pedido_valor DEFAULT 0,  -- mantido por trigger
    observacao          NVARCHAR(300) NULL,
    CONSTRAINT pk_pedido PRIMARY KEY (id),
    CONSTRAINT ck_pedido_status CHECK (status IN ('ORCAMENTO','FATURADO','CANCELADO')),
    CONSTRAINT ck_pedido_faturamento CHECK (
           (status = 'FATURADO'  AND data_faturamento IS NOT NULL)
        OR (status <> 'FATURADO' AND data_faturamento IS NULL)),
    CONSTRAINT ck_pedido_cancelamento CHECK (
           status <> 'CANCELADO' OR motivo_cancelamento IS NOT NULL),
    CONSTRAINT ck_pedido_datas CHECK (
           data_faturamento IS NULL OR data_faturamento >= data_orcamento),
    CONSTRAINT fk_pedido_cliente FOREIGN KEY (cliente_id) REFERENCES dbo.cliente (id),
    CONSTRAINT fk_pedido_representante FOREIGN KEY (representante_id)
        REFERENCES dbo.representante (id)
);
CREATE INDEX ix_pedido_cliente ON dbo.pedido (cliente_id, status, data_faturamento);
CREATE INDEX ix_pedido_representante ON dbo.pedido (representante_id, status);

/* ---------- 7. item_pedido: relacionamento N x N entre pedido e produto ---------- */
CREATE TABLE dbo.item_pedido (
    id             INT IDENTITY(1,1) NOT NULL,
    pedido_id      INT NOT NULL,
    produto_id     INT NOT NULL,
    quantidade     INT NOT NULL,
    preco_unitario DECIMAL(12,2) NOT NULL,
    CONSTRAINT pk_item_pedido PRIMARY KEY (id),
    CONSTRAINT uq_item_pedido UNIQUE (pedido_id, produto_id),   -- um produto aparece uma vez por pedido
    CONSTRAINT ck_item_quantidade CHECK (quantidade > 0),
    CONSTRAINT ck_item_preco CHECK (preco_unitario >= 0),
    CONSTRAINT fk_item_pedido FOREIGN KEY (pedido_id)
        REFERENCES dbo.pedido (id) ON DELETE CASCADE,
    CONSTRAINT fk_item_produto FOREIGN KEY (produto_id) REFERENCES dbo.produto (id)
);
CREATE INDEX ix_item_produto ON dbo.item_pedido (produto_id);

/* ---------- 8. meta: meta mensal de cada representante ---------- */
CREATE TABLE dbo.meta (
    id               INT IDENTITY(1,1) NOT NULL,
    representante_id INT NOT NULL,
    ano              SMALLINT NOT NULL,
    mes              TINYINT  NOT NULL,
    valor            DECIMAL(14,2) NOT NULL,
    CONSTRAINT pk_meta PRIMARY KEY (id),
    CONSTRAINT uq_meta UNIQUE (representante_id, ano, mes),
    CONSTRAINT ck_meta_mes CHECK (mes BETWEEN 1 AND 12),
    CONSTRAINT ck_meta_valor CHECK (valor >= 0),
    CONSTRAINT fk_meta_representante FOREIGN KEY (representante_id)
        REFERENCES dbo.representante (id)
);

/* ---------- 9. acao_contato: contato ativo feito pela equipe (tela Ação) ---------- */
CREATE TABLE dbo.acao_contato (
    id           INT IDENTITY(1,1) NOT NULL,
    cliente_id   INT NOT NULL,
    usuario_id   INT NOT NULL,
    lista        VARCHAR(10) NOT NULL,       -- de qual lista o cliente veio
    motivo       NVARCHAR(300) NOT NULL,     -- por que o sistema mandou ligar
    resultado    VARCHAR(15) NOT NULL,
    observacao   NVARCHAR(300) NULL,
    data_contato DATE NOT NULL CONSTRAINT df_acao_data DEFAULT CAST(GETDATE() AS DATE),
    CONSTRAINT pk_acao_contato PRIMARY KEY (id),
    CONSTRAINT ck_acao_lista CHECK (lista IN ('ORCAMENTO','CICLO')),
    CONSTRAINT ck_acao_resultado CHECK (resultado IN
        ('COMPROU','VAI_COMPRAR','SEM_INTERESSE','SEM_RESPOSTA')),
    CONSTRAINT fk_acao_cliente FOREIGN KEY (cliente_id) REFERENCES dbo.cliente (id),
    CONSTRAINT fk_acao_usuario FOREIGN KEY (usuario_id) REFERENCES dbo.usuario (id)
);
CREATE INDEX ix_acao_cliente ON dbo.acao_contato (cliente_id, lista, data_contato);

/* ---------- 10. movimento_estoque: alimentada por trigger ---------- */
CREATE TABLE dbo.movimento_estoque (
    id         INT IDENTITY(1,1) NOT NULL,
    produto_id INT NOT NULL,
    pedido_id  INT NULL,
    tipo       VARCHAR(10) NOT NULL,
    quantidade INT NOT NULL,
    saldo_apos INT NOT NULL,
    data_hora  DATETIME2(0) NOT NULL CONSTRAINT df_mov_data DEFAULT SYSDATETIME(),
    CONSTRAINT pk_movimento_estoque PRIMARY KEY (id),
    CONSTRAINT ck_mov_tipo CHECK (tipo IN ('SAIDA','ENTRADA','INICIAL')),
    CONSTRAINT fk_mov_produto FOREIGN KEY (produto_id) REFERENCES dbo.produto (id)
);

/* ---------- 11. log_auditoria: alimentada por trigger e procedures ---------- */
CREATE TABLE dbo.log_auditoria (
    id          INT IDENTITY(1,1) NOT NULL,
    tabela      VARCHAR(40) NOT NULL,
    operacao    VARCHAR(10) NOT NULL,
    registro_id INT NULL,
    detalhe     NVARCHAR(500) NULL,
    usuario_bd  NVARCHAR(128) NOT NULL CONSTRAINT df_log_usuario DEFAULT SUSER_SNAME(),
    data_hora   DATETIME2(0) NOT NULL CONSTRAINT df_log_data DEFAULT SYSDATETIME(),
    CONSTRAINT pk_log_auditoria PRIMARY KEY (id)
);
GO

PRINT 'Tabelas criadas. Execute agora o 02_dados.sql';
GO
