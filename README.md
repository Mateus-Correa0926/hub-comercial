# Hub Comercial

MVP do Projeto de Extensão (Fatec São José do Rio Preto, Informática para Negócios, 4º semestre, 2026.2).

Painel comercial para a **Elyplast**, distribuidora de embalagens de São José do Rio Preto/SP: orçamentos e pedidos,
metas, funil, ciclo do cliente, previsibilidade de recompra e uma lista diária de quem a equipe deve contatar.

Autor: Mateus Corrêa de Lima Oliveira.

## Entregas

| Entrega | Arquivo |
|---|---|
| Relatório do Projeto de Extensão (modelo da Fatec) | [docs/Relatorio_Projeto_Extensao_Hub_Comercial.docx](docs/Relatorio_Projeto_Extensao_Hub_Comercial.docx) · [PDF](docs/Relatorio_Projeto_Extensao_Hub_Comercial.pdf) |
| Planilha de Estatística | [docs/Planilha_Estatistica_Elyplast.xlsx](docs/Planilha_Estatistica_Elyplast.xlsx) |
| Scripts do banco (SQL Server) | [banco/](banco/) |
| Código-fonte da aplicação | [sistema/](sistema/) |
| Ilustrações (DER, SWOT, Ishikawa, Pareto, fluxograma, telas) | [docs/img/](docs/img/) |

As ilustrações e o relatório são gerados pelos scripts de `docs/_fontes/` e `docs/_scripts/`.

**Todos os dados são fictícios (simulados).** Nenhum dado real da empresa está no repositório. Nomes, CNPJs e valores foram gerados por script (`banco/gerar_dados.py`).

| Parte | Tecnologia |
|---|---|
| Banco | SQL Server (2017 ou mais novo, inclusive Express) |
| Sistema | Java 17, Spring Boot 3, JPA/Hibernate, Thymeleaf, Spring Security |
| Gráficos | Chart.js (já vem dentro do projeto, não precisa de internet) |

A explicação do sistema e das regras de negócio está em [docs/GUIA-DO-SISTEMA.md](docs/GUIA-DO-SISTEMA.md).

## Como rodar

### 1. Banco de dados

Abra o SQL Server Management Studio (SSMS) e execute os scripts da pasta `banco/`, **nesta ordem**:

| Script | O que faz |
|---|---|
| `01_tabelas.sql` | cria o banco `HubComercial` e as 11 tabelas |
| `02_dados.sql` | injeção de dados: 150 clientes, 48 produtos, cerca de 2.400 pedidos |
| `03_views_funcoes.sql` | 4 views e 3 funções |
| `04_procedures_triggers.sql` | 4 procedures e 3 triggers |
| `05_seguranca_backup.sql` | usuários do banco e backup |

As datas dos dados são relativas ao dia em que o `02_dados.sql` é executado. Para a base parecer "de hoje"
na apresentação, rode de novo os scripts 01 a 04 na véspera.

### 2. Permitir o login do sistema no SQL Server

O sistema entra no banco com o usuário `hub_app` (criado pelo script 05). Isso exige duas configurações,
feitas uma única vez:

1. **Modo misto de autenticação.** No SSMS: botão direito no servidor > Propriedades > Segurança >
   "Modo de Autenticação do SQL Server e do Windows".
2. **TCP/IP ligado.** No "SQL Server Configuration Manager": Configuração de Rede do SQL Server >
   Protocolos para SQLEXPRESS > TCP/IP > Habilitar. No mesmo programa, em Serviços do SQL Server,
   deixe o **SQL Server Browser** em execução.

Depois, reinicie o serviço "SQL Server (SQLEXPRESS)".

### 3. Sistema

Na pasta `sistema/`:

```
mvnw.cmd spring-boot:run
```

(No Linux ou Mac: `./mvnw spring-boot:run`.) A primeira execução baixa as dependências e demora alguns minutos.
Quando aparecer `Started HubApplication`, abra <http://localhost:8080>.

Se o seu SQL Server não for a instância `SQLEXPRESS`, ajuste a linha `spring.datasource.url` em
`sistema/src/main/resources/application.properties` (o arquivo traz o exemplo para a porta 1433).

### 4. Acessos de teste

Senha de todos: `123456`

| Login | Perfil | O que vê |
|---|---|---|
| `gestor` | GESTOR | tudo, de todos os representantes, e as telas de gestão |
| `ana`, `bruno`, `carla`, `diego`, `elaine`, `fabio` | RCA | só a própria carteira de clientes |

## Onde está cada requisito do trabalho

### Aplicação Web (Linguagens de Programação II)

| Requisito | Onde |
|---|---|
| 5 tabelas ou mais | 11 tabelas (`banco/01_tabelas.sql`) |
| Relacionamento N x N | `pedido` x `produto`, pela tabela `item_pedido` (entidade `ItemPedido`) |
| Login e logout | `SecurityConfig`, tela `/login` |
| 2 tipos de usuário | GESTOR e RCA: menus, dados e permissões diferentes |
| Cadastre-se, lembrete de senha, alterar perfil | `/cadastro`, `/esqueci-senha`, `/perfil` (`AuthController`) |
| CRUD completo | clientes, produtos, categorias, representantes, usuários, metas, pedidos e itens |
| Entidades com annotations | pacote `br.com.hubcomercial.entities` |

### Administração de Banco de Dados

| Requisito | Objeto no banco | Onde o Java chama |
|---|---|---|
| Procedure 1 | `sp_faturar_pedido` | botão Faturar do pedido (`OperacaoService.faturarPedido`) |
| Procedure 2 | `sp_cancelar_pedido` | botão Cancelar do pedido |
| Procedure 3 | `sp_registrar_contato` | botão "Contato feito" da tela Ação |
| Procedure 4 | `sp_distribuir_carteira` | tela Distribuir carteira |
| View 1 | `vw_ciclo_cliente` | tela Ciclo do cliente, ficha do cliente, visão geral |
| View 2 | `vw_funil_mensal` | tela Funil de orçamentos |
| View 3 | `vw_meta_realizado` | tela Metas e projeção, visão geral |
| View 4 | `vw_curva_abc_produto` | tela Curva ABC |
| Trigger 1 | `trg_item_pedido_total` | incluir, alterar ou remover item do pedido |
| Trigger 2 | `trg_pedido_estoque` | faturar ou cancelar pedido |
| Trigger 3 | `trg_cliente_auditoria` | salvar ou excluir cliente; distribuir carteira |
| Função que devolve variável | `fn_dias_uteis` | projeção da meta |
| Função que devolve tabela | `fn_previsibilidade` | tela Previsibilidade, ficha do cliente |
| Função que devolve variável tipo tabela | `fn_lista_acao` | tela Ação |
| Backup e restore (bônus) | `banco/05_seguranca_backup.sql` | executado no SSMS |

Todas as chamadas a views e funções estão em `AnaliseService`; as chamadas a procedures, em `OperacaoService`.

### API para o Postman

Autenticação: Basic Auth, com os mesmos logins (por exemplo `gestor` / `123456`).

| Método | Endereço |
|---|---|
| GET | `/api/visao-geral` |
| GET | `/api/ciclo?situacao=Risco de churn` |
| GET | `/api/previsibilidade?evidencia=FORTE` |
| GET | `/api/acao?lista=CICLO&meses=6` |
| GET | `/api/funil`, `/api/metas`, `/api/curva-abc` |
| POST | `/api/pedidos/{id}/faturar` (só gestor; chama a procedure) |

Entrando como RCA, a API devolve só a carteira dele. O gestor pode filtrar com `?rep=1`.

## Estrutura

```
banco/     scripts SQL Server e o gerador de dados fictícios
sistema/   aplicação Spring Boot
docs/      guia do sistema para a equipe
```
