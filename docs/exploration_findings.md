# Primeiro diagnóstico de entregas e avaliações

O notebook `notebooks/01_delivery_exploration.ipynb` e as views em `sql/explore_deliveries.sql` reproduzem os resultados. A fonte é a base pública histórica da Olist, atribuída no README.

## Recorte e denominadores

Compras de janeiro de 2017 a agosto de 2018. A escolha exclui os poucos pedidos de 2016 e os meses finais sem entregas elegíveis. O recorte contém 99.092 pedidos, com 96.203 entregas elegíveis e 6.531 atrasos, ou 6,79% dos elegíveis. A auditoria anterior continua cobrindo todos os 99.441 pedidos e tem taxa de 6,77% no histórico inteiro.

São meses inteiros no calendário. A base é uma fotografia histórica e não garante acompanhamento completo de todos os pedidos abertos. As taxas descrevem pedidos entregues elegíveis e o mês se refere à compra. O relatório também mostra quantos pedidos de cada mês ficaram elegíveis.

## Volume, frequência e gravidade

| UF do cliente | Pedidos elegíveis | Atrasos | Taxa de atraso | Mediana de dias entre os atrasados |
|---|---:|---:|---:|---:|
| SP | 40.399 | 1.817 | 4,50% | 5 |
| RJ | 12.310 | 1.495 | 12,14% | 9 |
| MG | 11.319 | 519 | 4,59% | 5 |
| BA | 3.253 | 396 | 12,17% | 7 |
| RS | 5.327 | 325 | 6,10% | 7 |

SP, RJ e MG concentram 3.831 atrasos, ou 58,66% do recorte. São os três segmentos iniciais quando o critério de prioridade é volume absoluto. RJ também apresenta taxa e gravidade maiores que SP e MG, justificando aprofundar o diagnóstico desse estado.

O critério de volume é explícito e não estima impacto de uma intervenção. A tabela completa inclui todas as UFs. Compare as taxas com seus denominadores, pois estados com poucos pedidos podem aparecer no topo de um ranking percentual.

Março de 2018 registra o maior volume e a maior taxa mensal, com 1.328 atrasos em 7.003 elegíveis, ou 18,96%. Também se destacam fevereiro de 2018, com 14,13%, e novembro de 2017, com 12,40%. A fonte, nesta etapa, não identifica o motivo desses picos.

## Avaliações e cobertura

| Grupo | Elegíveis | Avaliados | Notas 1 ou 2 | Cobertura de avaliações | Notas baixas entre avaliados |
|---|---:|---:|---:|---:|---:|
| Pontuais | 89.672 | 89.182 | 8.247 | 99,45% | 9,25% |
| Atrasados | 6.531 | 6.378 | 3.981 | 97,66% | 62,42% |

A diferença bruta é de 53,17 pontos percentuais. Nota baixa usa somente avaliações válidas e a resposta mais recente de cada pedido.

| Faixa | Avaliados | Notas baixas entre avaliados |
|---|---:|---:|
| Pontual | 89.182 | 9,25% |
| 1 a 3 dias | 1.851 | 32,14% |
| 4 a 7 dias | 1.748 | 67,68% |
| 8 a 14 dias | 1.446 | 80,15% |
| 15 dias ou mais | 1.333 | 78,32% |

A relação observada não é estritamente crescente em todas as faixas. A diferença entre as duas últimas faixas não foi submetida a teste estatístico.

## Comparação dentro do mesmo mês e UF

Uma verificação adicional usa 49 combinações de mês e UF com pelo menos 30 notas válidas em cada grupo. Esse limite foi escolhido para o recorte descritivo, sem interpretação de significância estatística. São 49.990 pedidos avaliados, cerca de 52,31% dos avaliados elegíveis.

Nesse mesmo subconjunto, as taxas brutas são 9,31% para pontuais e 63,47% para atrasados. Aplicando aos dois grupos os mesmos pesos por combinação, as taxas são 9,42% e 57,68%. Cada peso é a participação da combinação no total de avaliados incluídos. O notebook exibe as fórmulas no SQL e o tamanho do recorte.

O padrão se mantém após essa padronização descritiva. A análise continua condicionada à entrega elegível e à avaliação observada. Produto, vendedor, frete, expectativa e outros fatores podem estar associados às notas. Esses resultados não identificam o efeito causal do atraso nem uma transportadora responsável.

## Próxima investigação

Começar pelos pedidos de SP, RJ e MG e pelos picos mensais. Acrescentar itens e vendedores exige preservar a granularidade do pedido ou definir outra tabela fato, pois um pedido pode ter vários itens e vendedores. A reconciliação no Excel e no Power BI usará as mesmas regras e filtros antes de montar o painel.

## Validação

Todas as células foram executadas. O notebook compara contagens por UF e grupos de avaliação com cálculos independentes em pandas e reconcilia os totais mensais, estaduais e por faixa de atraso. Um teste com população sintética verifica limites do período, denominadores, notas ausentes e a padronização. O conjunto do projeto contém três testes aprovados nesta etapa.
