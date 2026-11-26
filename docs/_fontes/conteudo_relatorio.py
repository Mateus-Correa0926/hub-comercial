"""Monta o conteúdo do relatório (conteudo.json) que o preencher_relatorio.ps1 coloca no modelo da Fatec.
Uso: python -I conteudo_relatorio.py <schema.txt> <saida.json>"""
import json, sys, os

IMG = r'C:\hub-comercial\docs\img'
TEL = IMG + r'\telas'
PLA = IMG + r'\planilha'
GITHUB = 'https://github.com/Mateus-Correa0926/hub-comercial'

fig = [0]
def img(nome, legenda, larg=16.0):
    fig[0] += 1
    return {'t': 'img', 'path': nome, 'width_cm': larg, 'caption': f'Figura {fig[0]} – {legenda}'}
tab = [0]
def tabela(titulo, linhas, larguras, fonte=9):
    tab[0] += 1
    return [{'t': 'cap', 'text': f'Tabela {tab[0]} – {titulo}'},
            {'t': 'table', 'rows': linhas, 'widths': larguras, 'font': fonte}]
def p(t): return {'t': 'p', 'text': t}
def b(*itens): return {'t': 'bullets', 'items': list(itens)}
def h3(t): return {'t': 'h3', 'text': t}
def code(t): return {'t': 'code', 'text': t}
def fonte(t): return {'t': 'src', 'text': t}

S = {}

# ============================ ETAPA 1 – QUALIDADE ============================
S['Apresentação do negócio'] = [
    p('A organização estudada é a Elyplast, empresa de São José do Rio Preto/SP que atua no comércio atacadista de '
      'embalagens (CNAE 46.86-9-02), atendendo principalmente indústrias e marcas de cosméticos, alimentos, farmácias '
      'de manipulação e produtos químicos com frascos, potes, tampas, válvulas e acessórios. A venda é B2B, feita por '
      'representantes comerciais (RCA), cada um responsável por uma carteira de clientes, a partir de orçamentos que '
      'depois se convertem em pedidos faturados.'),
    p('A empresa não publica declaração formal de missão, visão e valores. A proposta abaixo foi elaborada para este '
      'trabalho a partir da observação do negócio e deve ser validada com a direção antes de ser divulgada.'),
    *tabela('Missão, visão e valores propostos', [
        ['Elemento', 'Proposta'],
        ['Missão', 'Fornecer embalagens adequadas a cada produto do cliente, com prazo confiável, orientação técnica e atendimento próximo.'],
        ['Visão', 'Ser, até 2030, a distribuidora de embalagens de referência do interior paulista pela confiabilidade de entrega e pela oferta de opções recicláveis.'],
        ['Valores', 'Compromisso com o prazo combinado; relacionamento de longo prazo com o cliente; decisões baseadas em dados; responsabilidade ambiental (reciclabilidade, logística reversa e redução de descarte); respeito e trabalho em equipe.'],
    ], [3.0, 13.0]),
    p('Meios de comunicação para os colaboradores:'),
    b('Quadro de missão, visão e valores na área comercial e no estoque, e no material de integração de novos colaboradores;',
      'Reunião semanal curta da equipe comercial (15 minutos), abrindo com um valor da semana ligado a um caso real;',
      'Painel “Visão geral” do Hub Comercial, que mostra a todos a mesma meta, o ritmo e os indicadores do processo;',
      'Grupo interno de mensagens para avisos de reposição, metas atingidas e reconhecimento de boas práticas;',
      'Avaliação semestral que considere os valores (por exemplo, prazo cumprido e registro correto do motivo de perda).'),
]

S['6.2.a PESTEL'] = [
    p('A análise PESTEL organiza os fatores externos que influenciam a Elyplast em seis dimensões.'),
    *tabela('Análise PESTEL da Elyplast', [
        ['Fator', 'Situação observada', 'Efeito para a empresa'],
        ['Político', 'Política Nacional de Resíduos Sólidos (Lei 12.305/2010) e acordos setoriais de embalagens; incentivos estaduais à economia circular.', 'Pressão por logística reversa e por fornecedores que comprovem destinação correta.'],
        ['Econômico', 'Preço da resina (PET, PP, PEAD) ligado ao petróleo e ao câmbio; juros altos que reduzem estoques dos clientes.', 'Margem apertada, reajustes frequentes e pedidos menores e mais frequentes.'],
        ['Social', 'Consumidor valoriza marcas sustentáveis; crescimento de pequenas marcas de cosméticos e alimentos.', 'Novos clientes de menor porte e procura por embalagens recicláveis.'],
        ['Tecnológico', 'Resinas recicladas (PCR), atendimento por WhatsApp, ERP e painéis de dados.', 'Oportunidade de diferenciar o atendimento e de vender com base em previsões de recompra.'],
        ['Ecológico (Ambiental)', 'Exigência de embalagens recicláveis, redução de plástico virgem e descarte correto de aparas e sobras.', 'Necessidade de linha sustentável e de controle do descarte no estoque.'],
        ['Legal', 'Normas da Anvisa para embalagens em contato com alimentos e cosméticos; LGPD para os dados de clientes.', 'Exige ficha técnica dos produtos e cuidado com os dados de contato dos clientes.'],
    ], [3.0, 7.0, 6.0]),
]

S['6.2.b SWOT'] = [
    img(IMG + r'\02_swot.png', 'Matriz SWOT da Elyplast', 15.5),
    fonte('Fonte: elaborado pelo autor (2026).'),
    p('Integração com missão, visão e valores: as forças (conhecimento técnico e carteira recorrente) sustentam a missão de '
      'orientar o cliente e entregar no prazo. As fraquezas ligadas ao acompanhamento manual de orçamentos e às rupturas '
      'de estoque ferem diretamente o valor “compromisso com o prazo combinado” e a visão de ser referência em '
      'confiabilidade. A oportunidade de embalagens recicláveis e a ameaça das exigências ambientais apontam para o valor '
      '“responsabilidade ambiental”. Por isso a melhoria escolhida (item 6.6) ataca as fraquezas internas que mais '
      'afastam a empresa da sua visão.'),
]

S['6.3.a Diagrama de Ishikawa'] = [
    p('O problema analisado é a perda de orçamentos: propostas enviadas que não se convertem em pedido. Nos últimos 12 meses '
      'foram 45 orçamentos cancelados, que somam R$ 203,1 mil em vendas perdidas (dados simulados do Hub Comercial). As causas '
      'foram levantadas pelo método dos 6M, incluindo as questões ambientais.'),
    img(IMG + r'\03_ishikawa.png', 'Diagrama de Ishikawa: causas da perda de orçamentos', 16.5),
    fonte('Fonte: elaborado pelo autor (2026).'),
    p('As causas ambientais (em verde) aparecem de duas formas: como exigência do cliente, que passa a pedir embalagens '
      'recicláveis e comprovação de logística reversa, e como desperdício interno, pelo descarte de aparas, sobras e '
      'embalagens de transporte. As causas de Método e Medição são as que a empresa consegue controlar mais rapidamente, '
      'sem investimento em equipamentos.'),
]

S['6.3.b Gráfico de Pareto'] = [
    p('Para priorizar as causas, os orçamentos cancelados foram agrupados pelo motivo registrado no sistema.'),
    *tabela('Motivos de cancelamento de orçamentos', [
        ['Motivo', 'Quantidade', '% do total', '% acumulado'],
        ['Fechou com outro fornecedor', '19', '23,2%', '23,2%'],
        ['Preço acima do concorrente', '19', '23,2%', '46,3%'],
        ['Produto sem estoque', '12', '14,6%', '61,0%'],
        ['Projeto do cliente adiado', '12', '14,6%', '75,6%'],
        ['Prazo de entrega longo', '12', '14,6%', '90,2%'],
        ['Cliente não respondeu', '8', '9,8%', '100,0%'],
        ['Total', '82', '100,0%', ''],
    ], [7.0, 3.0, 3.0, 3.0]),
    img(IMG + r'\04_pareto.png', 'Gráfico de Pareto dos motivos de cancelamento', 16.0),
    fonte('Fonte: Hub Comercial, dados simulados (2026).'),
    p('Os quatro primeiros motivos concentram 75,6% das perdas. “Fechou com outro fornecedor” e “preço acima do concorrente” '
      'indicam que o cliente decidiu sem que a empresa voltasse a falar com ele: o orçamento perdido leva em média 11,6 dias '
      'até ser dado como perdido, tempo suficiente para um retorno comercial. “Produto sem estoque” mostra a ligação entre '
      'o processo comercial e a reposição.'),
]

S['A partir as análises anteriores'] = [
    p('Processo escolhido: acompanhamento de orçamentos, do envio da proposta até o faturamento ou a perda. Ele concentra as '
      'principais causas do Ishikawa e os motivos de maior peso no Pareto, e já é registrado no Hub Comercial, o que permite '
      'medir sem trabalho manual.'),
    *tabela('Indicadores do processo de acompanhamento de orçamentos', [
        ['Indicador', 'Fórmula', 'Unidade', 'Valor atual (12 meses)', 'Meta proposta'],
        ['Taxa de conversão de orçamentos', 'faturados ÷ orçamentos criados × 100', '%', '92,8% (1.122 de 1.209)', '≥ 95%'],
        ['Orçamentos parados', 'orçamentos em aberto há mais de 15 dias', 'quantidade', '18', '0'],
        ['Valor perdido', 'soma dos orçamentos cancelados', 'R$ por mês', 'R$ 203,1 mil no ano (≈ R$ 16,9 mil/mês)', '−30%'],
        ['Tempo até a perda', 'média de dias entre orçamento e cancelamento', 'dias', '11,6', 'retorno em até 3 dias'],
        ['Perdas por falta de estoque', 'cancelamentos com motivo “sem estoque” ÷ cancelamentos', '%', '14,6%', '≤ 5%'],
    ], [3.6, 4.4, 1.8, 3.6, 2.6], 8.5),
    fonte('Fonte: Hub Comercial, dados simulados (2026).'),
    p('O indicador principal é a taxa de conversão (%), acompanhado diariamente pela quantidade de orçamentos parados, que é '
      'o indicador de ação: ele diz ao representante o que fazer hoje para não perder a venda.'),
]

S['Elaborar o fluxograma'] = [
    img(IMG + r'\05_fluxograma.png', 'Fluxograma do processo de orçamento a faturamento, com a melhoria proposta', 16.5),
    fonte('Fonte: elaborado pelo autor (2026).'),
    p('No processo atual, depois de enviar a proposta o representante aguarda e só volta a ligar “quando lembra”. As etapas em '
      'amarelo são as novas: o sistema coloca o orçamento sem resposta há mais de 3 dias na Lista de Ação do representante, '
      'que faz o retorno com um roteiro e informa a validade da proposta; se o cliente recusar, o motivo é escolhido em uma '
      'lista fixa, o que alimenta o Pareto do mês seguinte.'),
]

S['Sugestão de melhoria'] = [
    p('Melhoria proposta: acompanhamento ativo de orçamentos, com a Lista de Ação diária do Hub Comercial, follow-up com roteiro '
      'e prazo de validade, motivo de perda padronizado e aviso de reposição para itens de alto giro. A justificativa vem das '
      'ferramentas usadas: o Pareto mostra que 75,6% das perdas estão em quatro motivos que dependem de contato antes da '
      'decisão do cliente; o Ishikawa aponta Método e Medição como causas controláveis; e a SWOT liga o problema à visão de '
      'confiabilidade. O plano segue o ciclo PDCA e está detalhado em 5W2H.'),
    *tabela('Plano de ação 5W2H', [
        ['O quê (What)', 'Por quê (Why)', 'Quem (Who)', 'Quando (When)', 'Onde (Where)', 'Como (How)', 'Quanto (How much)'],
        ['Lista de Ação diária com orçamentos > 3 dias', 'Evitar que o cliente decida sem retorno', 'Gestor comercial', '1º mês', 'Hub Comercial', 'Função fn_lista_acao e tela Ação', 'Sem custo (já desenvolvido)'],
        ['Roteiro de follow-up e validade de 7 dias na proposta', 'Padronizar o contato e criar senso de prazo', 'Representantes', '1º mês', 'WhatsApp e telefone', 'Roteiro de 5 perguntas, revisado na reunião semanal', '4 h de treinamento'],
        ['Motivo de perda em lista fixa', 'Medir com confiança e alimentar o Pareto', 'Representantes', '1º mês', 'Hub Comercial', 'Campo obrigatório ao cancelar (procedure sp_cancelar_pedido)', 'Sem custo'],
        ['Aviso de reposição para itens de alto giro', 'Reduzir perdas por falta de estoque', 'Compras', '2º mês', 'Estoque', 'Curva ABC + estoque mínimo no sistema', 'Revisão do estoque mínimo'],
        ['Linha de embalagens recicláveis em destaque', 'Responder à exigência ambiental do cliente', 'Gestor e compras', '3º mês', 'Catálogo', 'Selecionar itens PCR e registrar ficha técnica', 'A orçar com fornecedores'],
    ], [2.6, 2.6, 1.9, 1.5, 1.9, 3.0, 2.5], 8),
    p('Verificação (PDCA): ao fim de cada mês o gestor compara a taxa de conversão, a quantidade de orçamentos parados e o '
      'Pareto de motivos com o mês anterior. Se a meta for atingida por três meses, a rotina vira padrão da empresa; se não, '
      'as causas do Ishikawa são revistas.'),
]

# ============================ ETAPA 2 – APLICAÇÃO WEB ============================
S['Interfaces gráficas desenvolvidas'] = [
    p('O Hub Comercial é uma aplicação web (Java 17, Spring Boot 3, Thymeleaf e Spring Security) com banco SQL Server. '
      'O visual segue um tema único: menu lateral retrátil com ícones, cartões e gráficos de linha. Há dois perfis: o '
      'GESTOR vê toda a empresa e as telas de gestão; o representante (RCA) vê apenas a própria carteira.'),
    img(TEL + r'\t01_login_rec.png', 'Tela de login', 7.5),
    img(TEL + r'\t02_cadastro_rec.png', 'Cadastre-se: o novo usuário fica pendente até o gestor liberar', 7.5),
    img(TEL + r'\t03_esqueci_senha_rec.png', 'Lembrete de senha', 7.5),
    img(TEL + r'\t04_visao_geral_gestor.png', 'Tela principal (Visão geral) do gestor, com o gráfico de linha venda × meta', 16),
    img(TEL + r'\t05_crud_clientes_lista.png', 'Modelo de CRUD: lista de clientes com busca, editar e excluir', 16),
    img(TEL + r'\t06_crud_clientes_form.png', 'Modelo de CRUD: formulário de cliente com validações', 16),
    img(TEL + r'\t08_pedido_detalhe.png', 'Pedido com itens (relação N × N), faturar e cancelar chamando procedures', 16),
    img(TEL + r'\t20_perfil.png', 'Alteração do próprio perfil', 16),
    img(TEL + r'\t22_visao_geral_rca.png', 'Visão do representante (RCA): sem o menu de gestão e só com a própria carteira', 16),
    img(TEL + r'\t23_rca_acesso_negado_rec.png', 'Controle de acesso: o RCA não abre telas do gestor', 7.5),
    p('Outras telas: Ação (quem contatar hoje), Orçamentos e pedidos, Produtos e estoque, Ciclo do cliente, Previsibilidade, '
      'Funil de orçamentos, Metas e projeção, Curva ABC, Distribuir carteira, Cadastro de metas, Representantes, Categorias, '
      'Usuários e Auditoria. Todas estão no repositório e no vídeo.'),
]

entidades = [
    ['Classe', 'Tabela', 'Atributos principais', 'Relacionamentos e anotações'],
    ['Cliente', 'cliente', 'razaoSocial, fantasia, cnpj, cidade, uf, telefone, email, ativo, criadoEm', '@ManyToOne Representante; @NotBlank, @Pattern (CNPJ com 14 dígitos, UF), @Email'],
    ['Representante', 'representante', 'nome, email, telefone, ativo', '@Column(unique) no nome; referenciado por Cliente, Pedido, Meta e Usuario'],
    ['Usuario', 'usuario', 'nome, email, login, senhaHash, lembreteSenha, perfil, ativo', '@ManyToOne Representante (opcional); perfil GESTOR ou RCA; senha com BCrypt'],
    ['Produto', 'produto', 'sku, descricao, preco, estoque, estoqueMinimo, ativo', '@ManyToOne Categoria; @DecimalMin, @Min para preço e estoque'],
    ['Categoria', 'categoria', 'nome', '@Column(unique); @NotBlank'],
    ['Pedido', 'pedido', 'dataOrcamento, status, dataFaturamento, dataCancelamento, motivoCancelamento, valorTotal, observacao', '@ManyToOne Cliente e Representante; @OneToMany itens; status e total são gravados pelo banco (insertable = false)'],
    ['ItemPedido', 'item_pedido', 'quantidade, precoUnitario', 'Classe associativa do N × N Pedido–Produto: dois @ManyToOne e @UniqueConstraint(pedido_id, produto_id)'],
    ['Meta', 'meta', 'ano, mes, valor', '@ManyToOne Representante; @UniqueConstraint(representante, ano, mês); @Min/@Max'],
    ['AcaoContato', 'acao_contato', 'lista, motivo, resultado, observacao, dataContato', '@ManyToOne Cliente e Usuario; gravada pela procedure sp_registrar_contato'],
    ['MovimentoEstoque', 'movimento_estoque', 'pedidoId, tipo, quantidade, saldoApos, dataHora', '@ManyToOne Produto; gravada pelo trigger trg_pedido_estoque'],
    ['LogAuditoria', 'log_auditoria', 'tabela, operacao, registroId, detalhe, usuarioBd, dataHora', 'Somente leitura no Java; gravada pelo trigger trg_cliente_auditoria'],
]
S['Classes, atributos e métodos'] = [
    p('As entidades ficam no pacote br.com.hubcomercial.entities. Cada classe é anotada com @Entity e @Table, tem chave '
      '@Id com @GeneratedValue(IDENTITY), validações do Bean Validation e os relacionamentos JPA. Os métodos são os getters e '
      'setters de cada atributo, mais métodos de apoio como isGestor() em Usuario e isOrcamento() em Pedido.'),
    *tabela('Entidades do pacote entities', entidades, [2.6, 2.6, 5.4, 5.4], 8),
    p('Trecho da classe associativa do relacionamento N × N entre Pedido e Produto:'),
    code('@Entity\n'
         '@Table(name = "item_pedido",\n'
         '       uniqueConstraints = @UniqueConstraint(name = "uq_item_pedido",\n'
         '                                            columnNames = {"pedido_id", "produto_id"}))\n'
         'public class ItemPedido {\n'
         '    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)\n'
         '    private Integer id;\n\n'
         '    @ManyToOne(fetch = FetchType.LAZY, optional = false)\n'
         '    @JoinColumn(name = "pedido_id", nullable = false)\n'
         '    private Pedido pedido;\n\n'
         '    @ManyToOne(fetch = FetchType.LAZY, optional = false)\n'
         '    @JoinColumn(name = "produto_id", nullable = false)\n'
         '    private Produto produto;\n\n'
         '    @Column(nullable = false)\n'
         '    private Integer quantidade;\n\n'
         '    @Column(name = "preco_unitario", nullable = false, precision = 12, scale = 2)\n'
         '    private BigDecimal precoUnitario;\n'
         '    // getters e setters\n'
         '}'),
]

S['Link do projeto no Github'] = [
    p('Repositório público com o código completo (front-end, back-end e scripts do banco), o README atualizado com o passo a '
      'passo de instalação, este relatório, a planilha e as ilustrações:'),
    {'t': 'link', 'text': GITHUB},
]

S['Vídeo demonstrativo'] = [
    {'t': 'p', 'text': 'Link do vídeo: [inserir aqui o link do Google Drive ou YouTube]', 'highlight': True},
    p('Roteiro do vídeo, que cobre o que o enunciado pede:'),
    b('Login com usuário inválido (mensagem de erro) e com o gestor; logout;',
      'Cadastre-se, lembrete de senha e alteração do perfil;',
      'CRUD de cliente: incluir, editar e excluir, mostrando cada operação na tabela cliente no SSMS;',
      'Validações: CNPJ com letras, e-mail inválido, preço negativo; tentativa de excluir cliente com pedidos (integridade referencial);',
      'Pedido: incluir itens (N × N), ver o total recalculado pelo trigger, faturar (procedure + trigger de estoque) e cancelar;',
      'Entrar como representante (ana) e mostrar que ele vê só a própria carteira e recebe “Acesso negado” nas telas do gestor;',
      'Mostrar no SSMS as tabelas log_auditoria e movimento_estoque preenchidas pelos triggers.'),
]

S['Diagrama do banco de dados'] = [
    img(IMG + r'\01_der.png', 'Diagrama Entidade-Relacionamento (DER) do banco HubComercial', 16.8),
    fonte('Fonte: elaborado pelo autor a partir do esquema do SQL Server (2026).'),
    p('O banco tem 11 tabelas. O relacionamento N × N está entre pedido e produto, resolvido pela tabela associativa '
      'item_pedido, que guarda os atributos da ligação (quantidade e preço praticado) e tem chave única (pedido_id, produto_id).'),
]

S['Injeção de dados'] = [
    p('O script banco/02_dados.sql carrega a base de testes. Ele é gerado pelo programa banco/gerar_dados.py, que cria dados '
      'fictícios coerentes (nomes, CNPJs válidos, sazonalidade e ciclos de recompra), com datas relativas ao dia da execução '
      'para que a base pareça sempre atual na apresentação.'),
    *tabela('Volume de dados carregado', [
        ['Tabela', 'Registros'], ['cliente', '150'], ['produto', '47'], ['categoria', '8'], ['representante', '6'],
        ['usuario', '7 (1 gestor e 6 RCAs)'], ['pedido', '2.367'], ['item_pedido', '6.577'], ['meta', '150'],
    ], [6.0, 6.0]),
    p('Trecho do script:'),
    code('USE HubComercial;\n'
         'DECLARE @h DATE = CAST(GETDATE() AS DATE);   -- datas relativas a hoje\n'
         'INSERT INTO dbo.pedido (id, cliente_id, representante_id, data_orcamento, status,\n'
         '                        data_faturamento, data_cancelamento, motivo_cancelamento, valor_total)\n'
         'VALUES\n'
         '(236, 14, 2, DATEADD(DAY,-63,@h), \'CANCELADO\', NULL, DATEADD(DAY,-50,@h),\n'
         '      N\'Prazo de entrega longo\', 9837.50),\n'
         '...'),
    p('Acessos de teste (senha 123456): gestor (perfil GESTOR) e ana, bruno, carla, diego, elaine e fabio (perfil RCA).'),
]

# ============================ ETAPA 3 – BANCO DE DADOS ============================
S['Sistema Java com Banco de Dados'] = [
    p('A aplicação se conecta ao SQL Server pelo driver JDBC da Microsoft. O acesso às tabelas é feito com Spring Data JPA '
      '(CRUD das entidades) e as chamadas a procedures, views e funções usam JdbcTemplate, concentradas nas classes '
      'OperacaoService e AnaliseService. O sistema entra no banco com o login hub_app, que só lê, grava e executa '
      '(não altera a estrutura).'),
    code('spring.datasource.url=jdbc:sqlserver://localhost;instanceName=SQLEXPRESS;databaseName=HubComercial;\n'
         '                      encrypt=true;trustServerCertificate=true\n'
         'spring.datasource.username=hub_app\n'
         'spring.jpa.hibernate.ddl-auto=none      # a estrutura vem dos scripts SQL'),
    p('Todos os dados podem ser vistos tanto nas telas do sistema quanto nas tabelas do SQL Server (SSMS), como mostra o vídeo.'),
]

# Dicionário de dados a partir do esquema real
desc = {
 'id': 'Identificador (IDENTITY)', 'nome': 'Nome', 'email': 'E-mail', 'telefone': 'Telefone', 'ativo': '1 = ativo, 0 = inativo',
 'criado_em': 'Data e hora do cadastro (padrão SYSDATETIME)', 'razao_social': 'Razão social', 'fantasia': 'Nome fantasia',
 'cnpj': 'CNPJ só com números', 'cidade': 'Cidade', 'uf': 'Estado (sigla)', 'representante_id': 'Representante responsável',
 'login': 'Login de acesso', 'senha_hash': 'Senha criptografada (BCrypt)', 'lembrete_senha': 'Frase de lembrete da senha',
 'perfil': 'GESTOR ou RCA', 'sku': 'Código do produto', 'descricao': 'Descrição', 'categoria_id': 'Categoria do produto',
 'preco': 'Preço de tabela', 'estoque': 'Saldo em estoque', 'estoque_minimo': 'Estoque mínimo', 'cliente_id': 'Cliente',
 'data_orcamento': 'Data do orçamento', 'status': 'ORCAMENTO, FATURADO ou CANCELADO', 'data_faturamento': 'Data do faturamento',
 'data_cancelamento': 'Data do cancelamento', 'motivo_cancelamento': 'Motivo da perda', 'valor_total': 'Total (calculado por trigger)',
 'observacao': 'Observação', 'pedido_id': 'Pedido', 'produto_id': 'Produto', 'quantidade': 'Quantidade',
 'preco_unitario': 'Preço praticado no pedido', 'ano': 'Ano', 'mes': 'Mês (1 a 12)', 'valor': 'Valor da meta',
 'usuario_id': 'Usuário que fez o contato', 'lista': 'CICLO ou ORCAMENTO', 'motivo': 'Por que o cliente está na lista',
 'resultado': 'SEM_RESPOSTA, SEM_INTERESSE, VAI_COMPRAR ou COMPROU', 'data_contato': 'Data do contato',
 'tipo': 'INICIAL, ENTRADA ou SAIDA', 'saldo_apos': 'Saldo depois do movimento', 'data_hora': 'Data e hora do registro',
 'tabela': 'Tabela alterada', 'operacao': 'INSERT, UPDATE ou DELETE', 'registro_id': 'Id do registro alterado',
 'detalhe': 'Valores alterados', 'usuario_bd': 'Login do banco que fez a alteração',
}
restr = {
 'usuario': 'CHECK perfil IN (GESTOR, RCA)', 'cliente': 'CHECK cnpj só dígitos', 'produto': 'CHECK preço ≥ 0; estoque e mínimo ≥ 0',
 'pedido': 'CHECK status; faturado exige data de faturamento; cancelado exige motivo; faturamento ≥ orçamento',
 'item_pedido': 'CHECK quantidade > 0 e preço ≥ 0; UNIQUE (pedido_id, produto_id)', 'meta': 'CHECK mês 1–12 e valor ≥ 0; UNIQUE (representante, ano, mês)',
 'acao_contato': 'CHECK lista e resultado', 'movimento_estoque': 'CHECK tipo', 'categoria': 'UNIQUE nome',
 'representante': 'UNIQUE nome', 'log_auditoria': 'Sem FK: preenchida pelo trigger trg_cliente_auditoria',
}
tabelas = {}
for l in open(sys.argv[1], encoding='utf-8-sig').read().splitlines()[2:]:
    if l.startswith('t|name'): break
    q = l.split('|')
    if len(q) >= 6 and q[0] and not q[0].startswith('-'): tabelas.setdefault(q[0], []).append(q[:6])
ordem = ['cliente', 'representante', 'usuario', 'categoria', 'produto', 'pedido', 'item_pedido', 'meta', 'acao_contato', 'movimento_estoque', 'log_auditoria']
dic = []
for t in ordem:
    linhas = [['Coluna', 'Tipo', 'Nulo', 'Chave', 'Descrição']]
    for _, col, tipo, nulo, chave, fk in tabelas[t]:
        k = 'PK' if chave == 'PK' else (f'FK → {fk}' if fk else ('UQ' if chave == 'UQ' else ''))
        linhas.append([col, tipo, 'sim' if nulo == 'YES' else 'não', k, desc.get(col, '')])
    dic.append({'t': 'p', 'text': f'Tabela {t} — restrições: {restr.get(t, "—")}', 'bold': True})
    dic.append({'t': 'table', 'rows': linhas, 'widths': [3.6, 3.0, 1.3, 3.0, 5.1], 'font': 8})

S['Administração de Banco de Dados'] = [
    h3('Diagrama de Entidade-Relacionamento (DER)'),
    p('O DER completo está na Figura do item “Diagrama do banco de dados” da Etapa 2, com as 11 tabelas, chaves e cardinalidades.'),
    h3('Dicionário de dados'),
    p('Para cada tabela: colunas, tipos, se aceita nulo, chaves e restrições (CHECK, UNIQUE e FOREIGN KEY). Todas as chaves '
      'estrangeiras usam a regra NO ACTION, que impede excluir um registro ainda referenciado (por exemplo, um cliente com '
      'pedidos); a única exceção é item_pedido → pedido, com ON DELETE CASCADE, porque os itens não existem sem o pedido.'),
    *dic,
    h3('Procedures (4)'),
    *tabela('Procedures e onde o Java as chama', [
        ['Procedure', 'O que faz (transação)', 'Chamada no sistema'],
        ['sp_faturar_pedido', 'Confere o estoque de todos os itens; se houver, muda o status para FATURADO dentro de uma transação. Se faltar, desfaz e devolve erro com THROW.', 'Botão Faturar do pedido (OperacaoService.faturarPedido)'],
        ['sp_cancelar_pedido', 'Exige o motivo, marca CANCELADO e, se já era venda, devolve o estoque.', 'Botão Cancelar pedido'],
        ['sp_registrar_contato', 'Grava o contato com o cliente (lista, resultado, observação) e valida o resultado.', 'Botão “Contato feito” da tela Ação'],
        ['sp_distribuir_carteira', 'Transfere os clientes de um representante para outro ou divide entre a equipe ativa, em rodízio pelo faturamento.', 'Tela Distribuir carteira'],
    ], [3.4, 8.0, 4.6], 8.5),
    code('// OperacaoService.java\n'
         'public void faturarPedido(Integer pedidoId, LocalDate data) {\n'
         '    jdbc.update("EXEC dbo.sp_faturar_pedido @pedido_id = ?, @data_faturamento = ?",\n'
         '                pedidoId, data == null ? null : java.sql.Date.valueOf(data));\n'
         '}'),
    h3('Views (4 consultas complexas)'),
    *tabela('Views e telas que as usam', [
        ['View', 'Consulta', 'Tela'],
        ['vw_ciclo_cliente', 'Intervalo médio entre compras de cada cliente, dias sem comprar e situação (no prazo, atrasado, risco de churn…).', 'Ciclo do cliente, ficha do cliente, Visão geral'],
        ['vw_funil_mensal', 'Por mês e representante: orçamentos, faturados, cancelados, em aberto, valores, dias para fechar e taxa de conversão.', 'Funil de orçamentos'],
        ['vw_meta_realizado', 'Meta × venda realizada por representante e mês, percentual e quanto falta.', 'Metas e projeção, Visão geral'],
        ['vw_curva_abc_produto', 'Venda por produto com percentual acumulado e classe A, B ou C (funções de janela).', 'Curva ABC'],
    ], [3.6, 8.4, 4.0], 8.5),
    h3('Triggers (3)'),
    *tabela('Triggers e a transação que os dispara', [
        ['Trigger', 'Disparo', 'Ação'],
        ['trg_item_pedido_total', 'INSERT, UPDATE, DELETE em item_pedido (incluir, alterar ou remover item no sistema)', 'Recalcula pedido.valor_total'],
        ['trg_pedido_estoque', 'UPDATE em pedido (faturar ou cancelar)', 'Baixa ou devolve o estoque e grava movimento_estoque'],
        ['trg_cliente_auditoria', 'INSERT, UPDATE, DELETE em cliente (salvar, excluir, distribuir carteira)', 'Grava log_auditoria com usuário e valores'],
    ], [4.0, 6.6, 5.4], 8.5),
    h3('Funções (3)'),
    *tabela('Funções e uso no sistema', [
        ['Função', 'Retorno', 'Uso'],
        ['fn_dias_uteis(@inicio, @fim)', 'Variável (INT): dias úteis no intervalo', 'Projeção de fechamento do mês e meta diária'],
        ['fn_previsibilidade(@representante_id)', 'Tabela (inline): ritmo de recompra por cliente e produto', 'Tela Previsibilidade e ficha do cliente'],
        ['fn_lista_acao(@representante_id, @meses)', 'Variável tipo tabela (@lista TABLE, multi-instrução)', 'Tela Ação: quem contatar hoje'],
    ], [5.0, 6.0, 5.0], 8.5),
]

S['Backup e Restore'] = [
    p('O script banco/05_seguranca_backup.sql cria os logins do banco (hub_app para o sistema e hub_leitura só para consulta), '
      'faz o backup completo com verificação e traz o roteiro de restore.'),
    code('BACKUP DATABASE HubComercial TO DISK = @arquivo\n'
         '  WITH INIT, FORMAT, CHECKSUM, NAME = N\'HubComercial - backup completo\';\n'
         'RESTORE VERIFYONLY FROM DISK = @arquivo WITH CHECKSUM;   -- confere a integridade\n\n'
         '-- restore (demonstração)\n'
         'ALTER DATABASE HubComercial SET SINGLE_USER WITH ROLLBACK IMMEDIATE;\n'
         'RESTORE DATABASE HubComercial FROM DISK = N\'...\\HubComercial.bak\' WITH REPLACE, RECOVERY, CHECKSUM;\n'
         'ALTER DATABASE HubComercial SET MULTI_USER;'),
    p('Teste realizado: o backup gerou o arquivo HubComercial.bak (6,52 MB, 826 páginas) e o RESTORE VERIFYONLY confirmou que o '
      'conjunto de backup é válido.'),
]

S['Considerações importantes'] = [
    p('Toda a solução foi desenvolvida em SQL Server (testada no SQL Server 2022; os scripts também funcionam no Express 2017 ou '
      'mais novo).'),
]

# ============================ ETAPA 4 – ESTATÍSTICA ============================
S['Etapa 4'] = [
    {'t': 'p', 'text': 'Resultados obtidos na planilha', 'bold': True},
    p('A planilha Planilha_Estatistica_Elyplast.xlsx (no repositório, pasta docs) usa os pedidos faturados de novembro/2025 a '
      'outubro/2026 (12 meses fechados, 1.147 pedidos, dados simulados) extraídos do banco HubComercial. Todos os resultados '
      'são fórmulas do Excel, então mudam se os dados mudarem.'),
    {'t': 'p', 'text': '5.1. Tabelas e gráficos', 'bold': True},
    img(PLA + r'\grafico_linha_venda_x_meta.png', 'Gráfico de linha: venda × meta por mês', 15),
    p('Em 12 meses a venda foi de R$ 5.206.679,00 contra meta de R$ 5.317.400,00 (97,9%); a meta foi batida em 3 meses.'),
    img(PLA + r'\grafico_colunas_venda_categoria.png', 'Gráfico de colunas: venda por categoria', 15),
    p('Frascos é a principal categoria (30,7% da venda), seguida de Tampas (16,3%).'),
    img(PLA + r'\grafico_pizza_situacao_clientes.png', 'Gráfico de setores: clientes por situação do ciclo de compra', 13),
    p('36 dos 150 clientes (24%) estão em “Risco de churn” ou “Recorrente atrasado”, que são o público da Lista de Ação.'),
    {'t': 'p', 'text': '5.2. Distribuição de frequências e histograma', 'bold': True},
    p('O valor dos pedidos foi dividido em 11 classes pela regra de Sturges (k = 1 + 3,322·log n), com amplitude de R$ 1.500. '
      'A classe modal é de R$ 1.500 a R$ 3.000, com 279 pedidos (24,3%).'),
    img(PLA + r'\grafico_histograma_valor_pedidos.png', 'Histograma do valor dos pedidos', 15),
    {'t': 'p', 'text': '5.3 e 5.4. Medidas de posição e de dispersão', 'bold': True},
    *tabela('Medidas do valor dos pedidos (n = 1.147)', [
        ['Medida', 'Valor', 'Interpretação'],
        ['Média', 'R$ 4.539,39', 'Valor típico de um pedido'],
        ['Mediana', 'R$ 3.992,50', 'Metade dos pedidos vale menos que isso; média > mediana indica assimetria à direita'],
        ['Moda', 'R$ 1.344,00', 'Repete-se só 3 vezes: com valores contínuos a classe modal é mais informativa'],
        ['Amplitude total', 'R$ 15.927,50', 'De R$ 367,50 a R$ 16.295,00'],
        ['Variância', '6.855.446,40 (R$²)', 'Base do desvio-padrão'],
        ['Desvio-padrão', 'R$ 2.618,29', 'Distância típica de um pedido em relação à média'],
        ['Coeficiente de variação', '57,7%', 'Dispersão alta: pedidos muito diferentes entre si (> 30%)'],
    ], [3.6, 3.6, 8.8], 8.5),
    {'t': 'p', 'text': '5.5 e 5.6. Regressão linear, dispersão e correlação', 'bold': True},
    p('Foi testada a relação entre o número de pedidos faturados no mês (X) e a venda do mês (Y), em 24 meses.'),
    img(PLA + r'\grafico_dispersao_regressao.png', 'Gráfico de dispersão com reta de regressão, equação e R²', 15),
    p('Equação: Ŷ = −89.445,97 + 5.278,25·X. Cada pedido a mais no mês acrescenta, em média, R$ 5.278 à venda. A correlação '
      'r = 0,873 é forte e positiva, e o R² = 76,3% indica que o número de pedidos explica cerca de três quartos da variação da '
      'venda mensal. Para 110 pedidos no mês, a previsão é de R$ 491.161,64. O intercepto negativo não tem sentido prático '
      '(não existe mês com zero pedidos). Com apenas os 12 meses mais recentes o R² cai para 5,2%, porque o número de '
      'pedidos quase não variou: um exemplo de que a amostra precisa ter variação para a regressão ser útil.'),
    p('Conclusão estatística: a venda depende mais da quantidade de pedidos do que de pedidos grandes, o que reforça a '
      'melhoria da Etapa 1: recuperar orçamentos parados e clientes atrasados aumenta diretamente a venda.'),
]

S['Conclusão'] = [
    p('O projeto entregou um MPV funcional para a Elyplast: o Hub Comercial, aplicação web em Java com SQL Server que reúne '
      'orçamentos, pedidos, metas, funil, ciclo de compra dos clientes e uma lista diária de quem a equipe deve contatar. O '
      'sistema cumpre os requisitos de Linguagens de Programação II (11 tabelas, relacionamento N × N, login com dois perfis, '
      'CRUD completo, cadastro, lembrete de senha e perfil) e de Administração de Banco de Dados (4 procedures, 4 views, 3 '
      'triggers, 3 funções dos três tipos pedidos, além de backup e restore).'),
    p('O estudo de qualidade mostrou que a principal perda do processo comercial está no acompanhamento dos orçamentos: '
      '75,6% dos cancelamentos se concentram em quatro motivos que dependem de contato com o cliente antes da decisão. A '
      'melhoria proposta usa o próprio sistema (Lista de Ação, motivo de perda padronizado e aviso de reposição) e tem '
      'indicadores claros para o ciclo PDCA. A análise estatística reforçou essa conclusão: a venda mensal acompanha o número '
      'de pedidos (R² = 76,3%), então recuperar orçamentos e clientes atrasados tem efeito direto no faturamento.'),
    p('As principais dificuldades foram configurar o SQL Server para o login do sistema (modo misto e TCP/IP), garantir que '
      'regras de negócio ficassem no banco (triggers e procedures) sem duplicar lógica no Java, e gerar dados fictícios '
      'realistas para os testes, já que dados reais da empresa não podem ser publicados. Como contribuição para a comunidade, '
      'o trabalho entrega à empresa um protótipo pronto para ser alimentado com dados reais, um diagnóstico de qualidade com '
      'plano de ação e uma planilha que pode ser reaproveitada mês a mês; o código fica aberto no GitHub para outros alunos '
      'e pequenas empresas da região.'),
]

DELETAR = ['Verificar integração com Missão', 'Por exemplo: tempo de espera', 'Justificar a melhoria através',
           'Parte do front-end desenvolvido', 'Explicação: colocar todas as classes', 'Criar o link público',
           'O vídeo deve mostrar o sistema', 'Gerar o DER e colocá-lo', 'Criar as primeiras inserções',
           'Vale lembrar que, se a aplicação', '<Escreva uma conclusão']

for blocos in S.values():
    for x in blocos:
        if x['t'] == 'img' and not os.path.exists(x['path']):
            sys.exit('imagem não encontrada: ' + x['path'])
json.dump({'secoes': [{'ancora': k, 'blocos': v} for k, v in S.items()], 'deletar': DELETAR,
           'aluno': 'Mateus Corrêa de Lima Oliveira', 'email': 'mateus.oliveira13@aluno.cps.gov.br', 'grupo': 'Hub Comercial'},
          open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', fig[0], 'figuras', tab[0], 'tabelas')
