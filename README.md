# Olist — Inteligência Logística e Experiência do Cliente

Projeto de portfólio para investigar atrasos nas entregas e sua associação com as avaliações dos clientes.

## Objetivo

Identificar segmentos que devem ser priorizados em uma investigação operacional, considerando volume de atrasos, gravidade e avaliações baixas.

## Status

Auditoria dos nove CSVs, tabela analítica por pedido, primeira análise exploratória e reconciliação no Excel concluídas e validadas. O notebook executado apresenta atrasos por mês e UF, cobertura das avaliações e comparação descritiva das notas. A planilha recalcula os indicadores com fórmulas nativas e compara os resultados com SQL. O dashboard e a implantação AWS são etapas futuras. Os dados da Olist são históricos e as cargas incrementais serão demonstradas por simulação documentada.

## Tecnologias

Python 3.13, SQL com DuckDB, Excel, Power BI e Git. A implantação demonstrativa na AWS com Terraform depende da confirmação da elegibilidade ao plano gratuito.

## Preparar o ambiente

```powershell
conda create -n portfolio-dados python=3.13 pip --override-channels -c conda-forge -y
conda activate portfolio-dados
python -m pip install -r requirements.txt
python -m ipykernel install --user --name portfolio-dados --display-name "Python (portfolio-dados)"
```

Se o ambiente já existir, comece pela ativação. No VS Code, selecione o interpretador ou kernel `Python (portfolio-dados)`.

## Obter os dados

```powershell
python src/download_data.py
```

O script baixa o arquivo público do Kaggle e extrai os nove CSVs esperados em `data/raw`. Os dados ficam fora do histórico Git. Se o Kaggle exigir login, baixe o ZIP pela página da base e execute `python src/download_data.py --archive "CAMINHO_DO_ZIP"`.

Fonte original de Olist e colaboradores, Brazilian E-Commerce Public Dataset by Olist, disponível no [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Consulte a licença e os termos na página original antes de redistribuir os dados.

## Estrutura

| Pasta | Conteúdo previsto |
|---|---|
| `data/raw` | CSVs originais, ignorados pelo Git |
| `data/processed` | Dados tratados, ignorados pelo Git |
| `src` | Scripts de ingestão e processamento |
| `notebooks` | Investigação e gráficos |
| `sql` | Modelo analítico e consultas |
| `tests` | Testes do processamento |
| `excel` | Auditoria e reconciliação |
| `dashboards` | Relatório Power BI |
| `infra` | Infraestrutura AWS em Terraform |
| `docs` | Definições de indicadores e decisões |

## Próximas entregas

1. Concluir os relacionamentos e a reconciliação por filtros, e montar as três páginas do Power BI.
2. Aprofundar a investigação dos segmentos prioritários com itens e vendedores.
3. Demonstrar cargas incrementais mensais.
4. Documentar os resultados e, se elegível, executar a demonstração AWS gratuita.

## Executar auditoria e construir a tabela

```powershell
conda activate portfolio-dados
python src/build_analytics.py
python -m pytest tests -q
```

O script executa `sql/build_orders.sql` no DuckDB. O relatório público está em [docs/data_audit.md](docs/data_audit.md) e as regras em [docs/metric_rules.md](docs/metric_rules.md).

`data/processed/current.json` informa a versão local ativa. Dentro dela ficam `olist.duckdb` (fontes, `analytics_orders` e `reconciliation`), `orders.parquet`, `reconciliation.csv`, `audit.json` e `audit.md`. Os arquivos de dados ficam fora do GitHub.

Primeiro resultado histórico com as regras documentadas: 99.441 pedidos preservados, 96.470 elegíveis e 6.534 atrasados, ou 6,77% dos elegíveis. A data prometida é interpretada como um dia de calendário.

## Custo

A execução local usa ferramentas já disponíveis no computador. A licença do Excel deve estar válida. A demonstração na AWS exige verificação prévia do plano gratuito e dos serviços disponíveis na conta. A publicação inicial do portfólio pode usar o GitHub e imagens do Power BI Desktop.

## Análise exploratória guiada

Abra [o notebook executado](notebooks/01_delivery_exploration.ipynb) para acompanhar código, explicações e tabelas. Os [achados e limites](docs/exploration_findings.md) apresentam o primeiro diagnóstico operacional.

```powershell
conda activate portfolio-dados
python src/run_exploration.py
python -m pytest tests -q
```

O notebook lê a versão auditada em modo somente leitura e cria views temporárias a partir de `sql/explore_deliveries.sql`. As verificações comparam os agrupamentos SQL com pandas. O script de execução salva o notebook depois que todas as células terminam com sucesso.

Os CSVs agregados ficam em `data/processed/exploration`, junto do manifesto que identifica a versão da fonte, o SQL e as bibliotecas. Para estudar interativamente, selecione `Python (portfolio-dados)` no VS Code e execute as células com Shift + Enter. Reexecutar é opcional para acompanhar a análise já realizada.

![Evolução mensal, volume por UF e avaliações por faixa de atraso](docs/images/delivery_exploration.png)

## Reconciliação no Excel

Baixe [a planilha com fórmulas](excel/reconciliacao-olist.xlsx) e acompanhe o [roteiro de leitura e atualização](docs/excel_reconciliation.md). Ela reúne os cálculos por mês e UF, as avaliações e 202 comparações com referências SQL.

```powershell
python src/export_excel_inputs.py
```

Esse comando exporta as contagens agregadas e as referências para conferência. A planilha entregue é uma fotografia editável da versão auditada, sem conexão automática. O guia explica como substituir as entradas e quando estender as fórmulas. Nenhum identificador de pedido é incorporado ao arquivo público.

## Construção do Power BI

O [modelo e roteiro Power BI](dashboards/powerbi/README.md) descrevem as cinco tabelas, relacionamentos, 14 medidas DAX e três páginas planejadas. As tabelas e medidas já foram criadas no serviço. A estrutura do relatório está salva e os visuais seguem em construção. As fontes locais são geradas com o comando abaixo.

```powershell
python src/export_powerbi_model.py
```

A exportação preserva uma linha por pedido e inclui referências por mês e UF para conferência. A primeira execução DAX confirmou as sete contagens, a mediana e o P90 do recorte. O [registro da construção](docs/powerbi_build_log.md) apresenta os resultados observados e o trabalho pendente.
