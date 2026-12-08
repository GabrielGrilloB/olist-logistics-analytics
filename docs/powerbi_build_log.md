# Construção no Power BI Service

## Situação em 08/12/2026

Construção parcial. As cinco consultas, o modelo semântico e a estrutura inicial do relatório foram criados no workspace pessoal, com o nome **Olist | Logística e Experiência do Cliente**. As 14 medidas foram persistidas. Os visuais das três páginas ainda não foram construídos.

A conta foi identificada na interface como gratuita. Não foi ativado teste de licença, assinatura ou alteração de capacidade. O fluxo de importação CSV utilizou a conexão organizacional de armazenamento oferecida pelo próprio serviço.

## O que foi feito e por quê

1. Importamos o CSV auditado com uma linha por pedido. O recorte de compras permanece de 01/01/2017 até 31/08/2018.
2. Definimos cabeçalhos e tipos explicitamente no Power Query. Isso corrigiu uma inconsistência nas etapas produzidas pelo assistente de importação.
3. Criamos as dimensões de calendário, estados, situação e faixa. A dimensão de estados foi conferida com 27 linhas, a de situação com três e a de faixa com seis. O calendário usa uma lista de 608 datas; sua prévia é limitada a 100 linhas.
4. Salvamos o modelo e a estrutura do relatório no workspace pessoal.
5. Executamos uma consulta DAX com 14 definições temporárias. Essa execução testa os cálculos no motor do Power BI.
6. Usamos **Atualizar o modelo com alterações (14)** para criar as medidas permanentes e conferimos sua presença no painel de dados.
7. Aplicamos o [script TMDL de medidas](../dashboards/powerbi/measures.tmdl) com formatos de contagem, percentual e dias. A interface confirmou **Alterações aplicadas ao modelo**.

`DEFINE MEASURE` pertence à consulta em execução. Para usar a medida nos gráficos, é necessário gravá-la no modelo. Essa diferença explica as etapas 5 e 6. O script TMDL altera as definições das medidas no modelo aberto; ele não cria os visuais. [Documentação de scripts TMDL](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-scripts), [exibição TMDL no Power BI](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-tmdl-view).

## Conferência observada no motor DAX

A consulta terminou com êxito, retornando 14 colunas e uma linha. Os seguintes valores exibidos coincidiram com as referências SQL e pandas.

| Indicador | DAX observado | Referência |
|---|---:|---:|
| Pedidos | 99.092 | 99.092 |
| Entregas elegíveis | 96.203 | 96.203 |
| Pedidos atrasados | 6.531 | 6.531 |
| Pedidos avaliados elegíveis | 95.560 | 95.560 |
| Notas baixas entre avaliados elegíveis | 12.228 | 12.228 |
| Avaliados pontuais | 89.182 | 89.182 |
| Avaliados atrasados | 6.378 | 6.378 |
| Mediana de dias entre atrasados | 7 | 7 |
| P90 de dias entre atrasados | 22 | 22 |

As cinco taxas foram retornadas na mesma consulta, mas a grade inicialmente as mostrou arredondadas a duas casas na escala fracionária, como `0.07`. Essa exibição não basta para comprovar a igualdade numérica das taxas. A conferência com precisão suficiente e a nova execução usando somente medidas permanentes ainda estão pendentes. A aplicação posterior dos formatos percentuais foi confirmada, mas os resultados não foram novamente executados nesta sessão.

## Trabalho pendente

- Inspecionar as chaves, cardinalidade, atividade e direção das três relações detectadas automaticamente com DimUF, DimSituacao e DimFaixa.
- Criar a relação ativa de DimCalendario.Data com FatoPedidos.DataCompra.
- Configurar as ordenações dos meses, situações e faixas e o calendário.
- Reconciliar as medidas permanentes no total e nos recortes SP, RJ, março de 2018, mês/UF e seleção vazia. As 51 referências locais estão em `validation_reference.csv` na versão exportada.
- Montar as páginas Visão geral, Diagnóstico logístico e Experiência do cliente.
- Aplicar e conferir o tema; salvar, reabrir e testar filtros, interações, estados vazios e legibilidade.
- Produzir as evidências visuais para o portfólio depois da validação final.

A sessão de controle do navegador perdeu a conexão durante a abertura do gerenciador de relações. A janela do Chrome foi identificada como minimizada e as tentativas de retomar o controle não restabeleceram a conexão. Nenhuma relação de calendário ou visual foi confirmada após essa interrupção. A retomada deve usar os objetos salvos, evitando criar modelos ou relatórios duplicados.
