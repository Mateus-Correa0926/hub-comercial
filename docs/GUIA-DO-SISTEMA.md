# Guia do sistema: Hub Comercial

Este guia é para a equipe do projeto. Ele explica o que o sistema faz, por que cada tela existe e as regras
por trás dos números, para que qualquer integrante consiga apresentar e responder perguntas.

## 1. O problema que o sistema resolve

Uma indústria de embalagens vende para outras empresas (farmácias de manipulação, fábricas de cosméticos,
alimentos). Nesse tipo de venda, o cliente compra **o mesmo produto várias vezes por ano**: o frasco acaba,
ele repõe. O dinheiro da empresa está na recompra, não na primeira venda.

Sem sistema, a equipe comercial trabalha assim:

- liga para quem lembra, e não para quem está na hora de comprar;
- só percebe que perdeu um cliente meses depois que ele parou;
- não sabe quantos orçamentos enviados ficaram sem resposta;
- descobre que não vai bater a meta na última semana do mês.

O Hub Comercial responde a quatro perguntas, todos os dias:

1. **Como está o mês?** Meta, venda e projeção de fechamento.
2. **O que está parado?** Orçamentos em aberto.
3. **Quem está para comprar ou está sumindo?** Ciclo do cliente e previsibilidade.
4. **Para quem eu ligo hoje, e por quê?** A tela Ação.

## 2. Quem usa

| Perfil | Quem é | O que vê e faz |
|---|---|---|
| **GESTOR** | gerente comercial | Vê todos os representantes. Fatura pedidos, cadastra metas, produtos e usuários, distribui carteira e consulta a auditoria. |
| **RCA** | representante comercial | Vê só os clientes da própria carteira. Cria orçamentos, registra contatos e acompanha a própria meta. |

O recorte por carteira é feito no servidor: mesmo digitando o endereço de um cliente de outro representante,
o RCA recebe "Acesso negado".

## 3. O caminho de uma venda

```
Orçamento  ──faturar──▶  Venda (faturado)
    │                        │
    └──cancelar──▶  Cancelado ◀──cancelar──┘
```

- Todo pedido nasce como **orçamento**. Enquanto é orçamento, dá para incluir e tirar produtos.
- **Faturar** transforma o orçamento em venda. O banco confere se há estoque de todos os itens; se não houver,
  recusa e diz qual produto faltou. Se houver, baixa o estoque.
- **Cancelar** exige um motivo. Os motivos alimentam a tela do funil ("por que os orçamentos não fecham").
- Depois de faturado ou cancelado, os itens ficam travados.

## 4. O ciclo do cliente

É a regra mais importante do sistema: uma régua única para dizer em que momento cada cliente está.

```
Novo ──▶ Em observação ──▶ Recorrente (no prazo / na janela / atrasado / risco de churn)
                  └──────▶ Compra única confirmada
```

### Os termos

| Termo | Regra |
|---|---|
| **Compra** | Um dia com pedido faturado. Dois pedidos no mesmo dia contam como uma compra. |
| **Ciclo** | A **mediana** dos dias entre uma compra e a seguinte, para aquele cliente. |
| **Compra esperada** | Última compra + ciclo. |
| **Janela** | Compra esperada, com 7 dias para antes e 7 para depois. |

### As situações

| Situação | Regra | O que significa para a equipe |
|---|---|---|
| **Em observação** | 1 compra, há menos de 90 dias | Cliente novo. Ainda não dá para saber se volta: é hora de acompanhar. |
| **Compra única confirmada** | 1 compra e 90 dias ou mais sem voltar | Comprou uma vez e não voltou. Vale entender por quê. |
| **Recorrente no prazo** | 2 ou mais compras e a janela ainda não abriu | Tudo certo, não precisa incomodar. |
| **Recorrente na janela** | hoje está dentro da janela | **É a hora de oferecer a reposição.** |
| **Recorrente atrasado** | passou da janela sem comprar | Sinal de alerta: ligar antes que esfrie. |
| **Risco de churn** | 2,5 ciclos ou mais sem comprar | Provavelmente já comprou de outro. Recuperação é difícil. |

*Churn* é o nome que se dá à perda de clientes.

### Por que a mediana e não a média

Imagine um cliente que compra a cada 30, 31, 29, 30 e, uma vez, 120 dias (ficou parado numa reforma).
A média dá 48 dias; a mediana dá 30. O ritmo verdadeiro dele é 30. A mediana não se deixa levar por um valor
fora do comum, e por isso é a medida usada.

### Por que 2,5 ciclos

Um atraso de alguns dias é normal. Com um ciclo inteiro de atraso, o cliente pulou uma compra. Com dois ciclos e
meio, ele pulou duas compras seguidas e mais um pouco: já não é atraso, é mudança de comportamento.

## 5. Previsibilidade de recompra

O ciclo olha o **cliente**. A previsibilidade desce um nível e olha o par **cliente × produto**: quando a
Farmácia X deve voltar a comprar o Frasco de 100 ml, e quantas unidades.

Para cada par com 3 compras ou mais, o banco calcula:

| Medida | O que é |
|---|---|
| **Intervalo** | Mediana dos dias entre as compras daquele produto por aquele cliente. |
| **Lote** | Mediana da quantidade comprada. |
| **CV do intervalo** | Coeficiente de variação = desvio-padrão ÷ média. Mede a regularidade. |
| **CV do lote** | O mesmo, para a quantidade. |
| **Próxima compra** | Última compra + intervalo, com uma faixa de ± 1 desvio-padrão. |

O **coeficiente de variação** é o que diz se dá para confiar na previsão. Um CV de 0,15 é um cliente que compra
"como um relógio". Um CV de 1,00 é um cliente sem ritmo: prever a data dele é chute.

### Evidência: quanto confiar

| Evidência | Regra | Como usar |
|---|---|---|
| **FORTE** | 6 ou mais compras, CV do intervalo até 0,60, CV do lote até 0,50, cliente comprou algo nos últimos 180 dias | Dá para planejar em cima. |
| **MODERADA** | 4 ou mais compras, CV do intervalo até 0,90, cliente ativo nos últimos 365 dias | Serve de guia, com margem. |
| **FRACA** | o restante | Só acompanhar. |

### Ação sugerida para cada par

| Ação | Quando | O que fazer |
|---|---|---|
| **PROGRAMAR** | ritmo e lote regulares | Propor entrega programada ao cliente. |
| **ACORDO** | lote regular e de valor alto | Negociar um contrato de fornecimento. |
| **ESTOQUE POR COBERTURA** | compra com frequência, mas sem regularidade | Manter estoque para atender quando pedir. |
| **SOB PEDIDO** | sem ritmo, ou cliente parado há mais de um ano | Não reservar estoque: produzir ou comprar só quando pedirem. |

Essa tela serve à equipe comercial (quem abordar) e também a compras e produção (o que ter em estoque).

## 6. A tela Ação: para quem ligar hoje

As telas anteriores são análise. A Ação transforma a análise em **tarefa**.

### O motivo de existir

- Vender para quem já compra custa muito menos do que conquistar um cliente novo.
- O melhor momento para ligar é quando o cliente está para comprar ou acabou de pedir preço.
- Sem uma lista, cada representante liga para quem lembra, e os clientes "silenciosos" somem sem ninguém notar.
- Com a lista, o gestor consegue cobrar: quantos contatos da fila foram feitos, e com que resultado.

### As duas listas

| Lista | Quem entra | Prioridade |
|---|---|---|
| **Orçamentos em aberto** | clientes com orçamento que não foi faturado nem cancelado | **Quente** (até 7 dias), **Morno** (8 a 30), **Frio** (mais de 30) |
| **Ciclo do cliente** | recorrentes **atrasados** (ainda recuperáveis) e os que estão **na janela** de compra agora | atrasados primeiro |

Os clientes em **risco de churn** não entram na lista do dia a dia: são tratados à parte, pela tela Ciclo do
cliente, porque pedem outra abordagem (visita, proposta especial).

### Cada linha traz o motivo

O sistema não diz só "ligue para a Farmácia X". Ele escreve o porquê, por exemplo:

> Costuma comprar a cada 32 dias e está há 51 dias sem comprar. A compra era esperada em 07/11/2026.
> Ligue antes que vire risco de perda.

Isso dá ao representante o argumento da ligação e deixa o registro de por que o contato foi feito.

### A janela é sempre de 3, 6 ou 9 meses

Nunca uma data fechada. Escolher "só este mês" faria um pico isolado guiar a decisão. O padrão é 6 meses.

### Registrar o contato

Depois de ligar, o representante escolhe o resultado (**Comprou**, **Vai comprar**, **Sem interesse**,
**Sem resposta**), escreve uma observação se quiser e clica em **Contato feito**. O cliente é riscado e vai
para o fim da lista.

- Na lista de orçamentos, o contato vale até aparecer um orçamento novo daquele cliente.
- Na lista do ciclo, o contato vale por 30 dias.
- **Desfazer** devolve o cliente para a lista.

O histórico de contatos de cada cliente fica na ficha dele.

## 7. Distribuir a carteira para a equipe

**Carteira** é o conjunto de clientes de um representante. Quando alguém sai da empresa ou se afasta, os
clientes dele ficam sem dono: ninguém liga, ninguém vê na lista de Ação, e em poucos meses viram churn.

A tela **Distribuir carteira** (só o gestor) resolve isso de duas formas:

| Opção | O que acontece |
|---|---|
| **Para um representante** | Todos os clientes vão para a pessoa escolhida. Serve para substituição direta ou afastamento temporário. |
| **Dividir entre a equipe ativa** | O sistema ordena os clientes pelo faturamento dos últimos 12 meses e entrega um para cada representante, em rodízio. |

O rodízio por faturamento existe para ser **justo**: se a divisão fosse por ordem alfabética, um representante
poderia receber todos os clientes grandes. Do jeito que está, o maior cliente vai para o primeiro, o segundo
maior para o segundo, e assim por diante.

O que mais acontece na distribuição:

- os orçamentos em aberto acompanham o cliente;
- cada troca fica gravada na **Auditoria**, com o nome de quem era e de quem ficou;
- tudo ocorre em uma única transação: se algo falhar no meio, nada muda;
- o gestor pode marcar para já **inativar** o representante que saiu.

## 8. As outras telas

| Tela | Para que serve |
|---|---|
| **Visão geral** | O resumo do dia: venda do mês contra a meta, projeção, orçamentos em aberto, contatos a fazer e produtos abaixo do mínimo. |
| **Metas e projeção** | Projeção = venda até hoje ÷ dias úteis passados × dias úteis do mês. Meta diária reajustada = o que falta ÷ dias úteis que restam. |
| **Funil de orçamentos** | Dos orçamentos criados em cada mês, quantos viraram venda, em quantos dias, e por que os outros não fecharam. |
| **Curva ABC** | Quais produtos somam 80% da venda (classe A). Produto A abaixo do estoque mínimo é prioridade. |
| **Ficha do cliente** | Tudo sobre um cliente: situação no ciclo, produtos que costuma comprar, pedidos e contatos. |
| **Auditoria** | O que o próprio banco registrou: alterações de clientes, trocas de carteira e movimentos de estoque. |

## 9. Onde cada regra mora

As regras de negócio ficam no **banco de dados**, e não no Java. O Java filtra pelo usuário e mostra.

| Regra | Objeto no SQL Server |
|---|---|
| Ciclo do cliente | view `vw_ciclo_cliente` |
| Previsibilidade | função `fn_previsibilidade` |
| Lista de Ação | função `fn_lista_acao` |
| Registrar contato com o motivo | procedure `sp_registrar_contato` |
| Faturar e cancelar | procedures `sp_faturar_pedido` e `sp_cancelar_pedido` |
| Baixa e devolução de estoque | trigger `trg_pedido_estoque` |
| Total do pedido | trigger `trg_item_pedido_total` |
| Distribuição de carteira | procedure `sp_distribuir_carteira` |
| Auditoria de clientes | trigger `trg_cliente_auditoria` |
| Dias úteis | função `fn_dias_uteis` |
| Funil, metas e curva ABC | views `vw_funil_mensal`, `vw_meta_realizado`, `vw_curva_abc_produto` |

## 10. Roteiro sugerido para o vídeo

1. Entrar como `gestor`. Mostrar a visão geral e trocar o filtro de representante.
2. **Clientes**: cadastrar um cliente, editar e mostrar o registro na Auditoria (trigger).
3. **Pedidos**: criar um orçamento, incluir dois produtos e mostrar o total mudando sozinho (trigger).
4. Tentar faturar um orçamento com quantidade maior que o estoque: o banco recusa (procedure).
5. Corrigir a quantidade e faturar. Mostrar o estoque baixado e o movimento na Auditoria (trigger).
6. **Ação**: registrar um contato e mostrar o motivo gravado na ficha do cliente (procedure e função).
7. **Ciclo do cliente** e **Previsibilidade**: explicar uma linha de cada.
8. **Distribuir carteira**: dividir a carteira de um representante e mostrar a Auditoria.
9. Sair e entrar como `ana`: mostrar que o menu de Gestão sumiu e que só aparecem os clientes dela.
10. Tentar abrir, como `ana`, o endereço de um cliente de outro representante: "Acesso negado".
11. No SSMS, mostrar as mesmas informações nas tabelas e executar o backup.
