# Modelo e relatório Power BI

As cinco tabelas foram importadas no Power BI Service e as 14 medidas foram criadas no modelo. Uma consulta DAX confirmou as contagens do recorte, a mediana e o P90. O relatório foi salvo como estrutura inicial, ainda sem visuais. Relacionamentos, ordenação, conferência dos filtros e montagem das três páginas permanecem em andamento. O [registro da construção](../../docs/powerbi_build_log.md) distingue o que foi observado das etapas pendentes.

## Fontes e reprodução

```powershell
conda activate portfolio-dados
python src/export_powerbi_model.py
```

O exportador abre a versão auditada em modo somente leitura. O arquivo `data/processed/powerbi/current.json` aponta para a exportação aprovada, com cinco CSVs, o manifesto e os resultados esperados para conferência. Os dados ficam fora do GitHub. Na construção pelo navegador, FatoPedidos.csv foi enviado pela interface de importação e as dimensões foram geradas em Power Query. Os [modelos de consultas M](powerquery/README.md) reproduzem essas transformações com o endereço da fonte a configurar.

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

O desenho requer quatro relações de um para muitos, com filtros da dimensão para a fato. A inspeção final das relações no serviço ainda está pendente; o calendário precisa ser ligado à data da compra. Antes da exportação, o código verifica unicidade e ausência de chaves vazias nas dimensões, correspondência de todas as chaves da fato e unicidade dos pedidos. Essa separação permite filtrar e agrupar pelas dimensões e resumir os pedidos na fato. [Orientação da Microsoft para modelo estrela](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema)

## Tipos e ordenação

- PedidoID, UF, StatusPedido e Situacao são texto. PedidoID preserva o identificador público da fonte, sem incluir identificadores de clientes ou comentários.
- DataCompra, DataPrevista e DataEntrega são datas. No CSV, usam o formato ISO `aaaa-mm-dd`.
- Elegivel, Atrasado, DiasAtraso, Nota, AvaliacaoValida, NotaBaixa e FaixaID são inteiros. Atrasado e DiasAtraso permanecem vazios nos pedidos inelegíveis. NotaBaixa permanece vazia quando não há nota válida.
- Ordene DimCalendario.AnoMes por AnoMesOrdem e Mes por MesNumero. DimCalendario.Data será a coluna de data do calendário.
- Ordene DimFaixa.Faixa por FaixaID e DimSituacao.Situacao por Ordem.

## Medidas DAX

`measures.dax` é uma consulta de validação com 14 medidas e uma linha de resultados. `DEFINE MEASURE` cria medidas temporárias para essa consulta. Na construção realizada, a opção **Atualizar o modelo com alterações (14)** gravou as medidas permanentes. Depois, [measures.tmdl](measures.tmdl) aplicou os formatos de números, percentuais e dias pela exibição TMDL. Esse script substitui as definições das 14 medidas listadas no modelo aberto; confira o destino antes de reaplicá-lo. Ele não contém as tabelas, os dados ou os visuais.

A taxa de atraso divide pedidos atrasados por entregas elegíveis. Notas baixas usa avaliações 1 ou 2 e seu percentual considera somente avaliações válidas entre pedidos elegíveis. Os filtros de elegibilidade usam KEEPFILTERS para intersectar a seleção corrente. DIVIDE deixa a taxa em branco quando o denominador é zero. [KEEPFILTERS](https://learn.microsoft.com/en-us/dax/keepfilters-function-dax), [DIVIDE](https://learn.microsoft.com/en-us/dax/divide-function-dax)

Mediana e P90 usam somente os pedidos atrasados. P90 usa PERCENTILE.INC com 0,9 e corresponde ao percentil inclusivo, com interpolação. Não se deve somar percentis ou tirar a média das medianas dos estados. [PERCENTILE.INC](https://learn.microsoft.com/en-us/dax/percentile-inc-function-dax)

Os resultados de referência foram calculados com pandas e comparados com as views SQL. A leitura de volta do CSV também foi conferida. Em 08/12/2026, a consulta foi executada com sucesso no motor DAX e retornou 14 colunas e uma linha. Sete contagens, a mediana e o P90 coincidiram com a referência. A grade apresentou as taxas arredondadas; sua comparação com precisão suficiente e a execução dos recortes continuam pendentes.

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

A criação está direcionada ao Power BI no navegador. Login e conta gratuita foram verificados. O modelo e a estrutura inicial do relatório foram salvos no workspace pessoal. Nenhuma assinatura, teste de licença ou mudança de capacidade foi iniciada. A construção dos visuais foi interrompida pela perda da conexão de controle com o navegador e será retomada a partir dos objetos salvos. O relatório ainda não está concluído nem publicado para acesso público.
