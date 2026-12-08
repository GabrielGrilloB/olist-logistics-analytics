# Modelo e relatório Power BI

As fontes locais, o desenho do modelo e as definições DAX estão preparados. A importação, a criação das medidas persistentes, a execução DAX e a montagem do relatório no serviço permanecem pendentes de autenticação na conta escolhida pelo usuário. Este diretório contém a preparação do projeto.

## Fontes e reprodução

```powershell
conda activate portfolio-dados
python src/export_powerbi_model.py
```

O exportador abre a versão auditada em modo somente leitura. O arquivo `data/processed/powerbi/current.json` aponta para a exportação aprovada, com cinco CSVs, o manifesto e os resultados esperados para conferência. Os dados ficam fora do GitHub e podem ser enviados ao serviço pela interface autorizada depois do login.

| Tabela | Granularidade | Linhas |
|---|---|---:|
| FatoPedidos | Um pedido | 99.092 |
| DimCalendario | Um dia de calendário | 608 |
| DimUF | Uma UF do cliente | 27 |
| DimSituacao | Uma situação da entrega | 3 |
| DimFaixa | Uma faixa de atraso | 6 |

O recorte continua sendo compras de janeiro de 2017 a agosto de 2018. Datas de entrega e previsão são preservadas como atributos. A relação ativa de calendário usa a data da compra.

## Relacionamentos

```mermaid
flowchart LR
    Calendario[DimCalendario.Data] -->|DataCompra| Pedidos[FatoPedidos]
    UF[DimUF.UF] -->|UF| Pedidos
    Situacao[DimSituacao.Situacao] -->|Situacao| Pedidos
    Faixa[DimFaixa.FaixaID] -->|FaixaID| Pedidos
```

As quatro relações são de um para muitos, com filtros da dimensão para a fato. Antes da exportação, o código verifica unicidade e ausência de chaves vazias nas dimensões, correspondência de todas as chaves da fato e unicidade dos pedidos. Essa separação permite filtrar e agrupar pelas dimensões e resumir os pedidos na fato. [Orientação da Microsoft para modelo estrela](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema)

## Tipos e ordenação

- PedidoID, UF, StatusPedido e Situacao são texto. PedidoID preserva o identificador público da fonte, sem incluir identificadores de clientes ou comentários.
- DataCompra, DataPrevista e DataEntrega são datas. No CSV, usam o formato ISO `aaaa-mm-dd`.
- Elegivel, Atrasado, DiasAtraso, Nota, AvaliacaoValida, NotaBaixa e FaixaID são inteiros. Atrasado e DiasAtraso permanecem vazios nos pedidos inelegíveis. NotaBaixa permanece vazia quando não há nota válida.
- Ordene DimCalendario.AnoMes por AnoMesOrdem e Mes por MesNumero. DimCalendario.Data será a coluna de data do calendário.
- Ordene DimFaixa.Faixa por FaixaID e DimSituacao.Situacao por Ordem.

## Medidas DAX

`measures.dax` é uma consulta de validação com 14 medidas e uma linha de resultados. `DEFINE MEASURE` cria medidas temporárias para essa consulta. A criação das medidas permanentes no modelo é uma etapa separada da montagem no Power BI.

A taxa de atraso divide pedidos atrasados por entregas elegíveis. Notas baixas usa avaliações 1 ou 2 e seu percentual considera somente avaliações válidas entre pedidos elegíveis. Os filtros de elegibilidade usam KEEPFILTERS para intersectar a seleção corrente. DIVIDE deixa a taxa em branco quando o denominador é zero. [KEEPFILTERS](https://learn.microsoft.com/en-us/dax/keepfilters-function-dax), [DIVIDE](https://learn.microsoft.com/en-us/dax/divide-function-dax)

Mediana e P90 usam somente os pedidos atrasados. P90 usa PERCENTILE.INC com 0,9 e corresponde ao percentil inclusivo, com interpolação. Não se deve somar percentis ou tirar a média das medianas dos estados. [PERCENTILE.INC](https://learn.microsoft.com/en-us/dax/percentile-inc-function-dax)

Os resultados de referência foram calculados com pandas e comparados com as views SQL. A leitura de volta do CSV também foi conferida. Isso valida a exportação e os valores esperados. A execução dessas medidas no motor DAX ainda está pendente.

| Medida de referência | Resultado no recorte |
|---|---:|
| Pedidos | 99.092 |
| Entregas elegíveis | 96.203 |
| Pedidos atrasados | 6.531 |
| Taxa de atraso | 6,79% |
| Pedidos avaliados elegíveis | 95.560 |
| Notas baixas entre avaliados elegíveis | 12.228 |
| Cobertura de avaliações dos elegíveis | 99,33% |
| Notas baixas entre pontuais avaliados | 9,25% |
| Notas baixas entre atrasados avaliados | 62,42% |
| Mediana de dias entre atrasados | 7 |
| P90 de dias entre atrasados | 22 |

`validation_reference.csv` contém os totais e referências para todas as UFs, todos os meses e uma seleção vazia. A reconciliação DAX deverá incluir o total, SP, RJ, março de 2018, um cruzamento mês/UF e uma seleção sem pedidos.

## Composição planejada do relatório

### Visão geral

Quatro cartões mostram pedidos, entregas elegíveis, atrasos e taxa de atraso. Uma linha mostra a taxa por mês da compra e um gráfico de barras mostra as UFs com maior volume de atrasos. Os filtros globais iniciais serão período da compra e UF. O título identifica o histórico de 2017 a 2018.

### Diagnóstico logístico

Comparar quantidade e taxa de atraso por UF. A matriz de investigação inclui elegíveis, atrasos, taxa, mediana e P90. O detalhamento por mês permite investigar um pico dentro do estado escolhido. A data de entrega é um atributo, sem substituir silenciosamente o mês da compra.

### Experiência do cliente

Comparar percentual de notas baixas por faixa de atraso. Os tooltips apresentam avaliados válidos e cobertura. Uma tabela mostra pontuais e atrasados com numeradores e denominadores. Pedidos inelegíveis ficam fora das medidas de entrega e avaliação. O desenho é descritivo e preserva a limitação de associação sem conclusão causal.

O tema `theme.json` mantém as cores da análise exploratória. A aplicação do tema e o desenho dos visuais serão verificados no serviço.

## Critérios de conclusão no Power BI

1. Confirmar conta, tenant, workspace e permissões do destino.
2. Verificar se os recursos disponíveis na conta atendem à construção sem custo adicional.
3. Importar as fontes pelo fluxo suportado e conferir seus tipos.
4. Configurar relacionamentos, ordenação e medidas persistentes.
5. Executar a reconciliação DAX com as referências locais.
6. Construir e salvar o relatório com suas três páginas.
7. Reabrir o relatório e testar filtros, interações, seleção vazia e legibilidade.

A criação está direcionada ao Power BI no navegador. Login, verificação de conta e eventual MFA são feitos pelo usuário. Nenhuma assinatura, teste de licença ou mudança de capacidade foi iniciada. O relatório ainda não foi criado no serviço. Uma publicação pública exige uma decisão explícita sobre o resultado e sua audiência.
