# Consultas Power Query

Cada arquivo `.m` contém o conteúdo de uma consulta do Editor Avançado. São modelos das transformações utilizadas na construção pelo navegador. O endereço pessoal da fonte foi substituído por um marcador.

| Consulta | Função |
|---|---|
| [FatoPedidos](FatoPedidos.m) | Lê o CSV UTF-8, promove os cabeçalhos e define os 14 tipos de coluna. |
| [DimUF](DimUF.m) | Seleciona estados dos pedidos, remove repetições e ordena a lista. |
| [DimSituacao](DimSituacao.m) | Define as três situações e sua ordem de apresentação. |
| [DimFaixa](DimFaixa.m) | Define os seis códigos de faixa usados nos pedidos. |
| [DimCalendario](DimCalendario.m) | Gera os 608 dias do recorte e os campos de ordenação de meses. |

## Como reproduzir no navegador

1. Gere as fontes com `python src/export_powerbi_model.py` e encontre a versão em `data/processed/powerbi/current.json`.
2. Importe `FatoPedidos.csv` pela opção CSV do Power BI Service. Verifique a conexão escolhida e os tipos na prévia.
3. Abra o Editor Avançado da consulta `FatoPedidos`. O fluxo de upload fornece o endereço da origem. No modelo deste diretório, configure `UrlCSV` com esse endereço, preservando a conexão autorizada.
4. Crie as outras quatro consultas e use exatamente os nomes dos arquivos, sem `.m`. No fluxo realizado, usamos **Referência** para abrir uma nova consulta e substituímos seu conteúdo no Editor Avançado. Ao final, somente DimUF continua referenciando FatoPedidos.
5. Confira as consultas antes de criar o relatório. A grade pode mostrar apenas uma prévia de 100 linhas. Ela não comprova o total de pedidos carregados.
6. Depois da carga, configure as relações e ordenações indicadas no [roteiro](../README.md), crie as medidas e reconcilie os resultados no motor DAX.

Na importação realizada, o assistente exibiu etapas de promoção de cabeçalhos e tipos que não estavam presentes no script efetivamente gerado. Isso causou o erro de etapa não encontrada. A definição explícita de `Origem`, `Cabecalhos` e `Tipos` corrigiu a consulta; a avaliação seguinte retornou uma tabela com 14 colunas.

`en-US` é a cultura de conversão para as datas ISO do CSV. `pt-BR` define os rótulos de meses do calendário. Campos vazios permanecem nulos; pedidos inelegíveis não são convertidos em entregas pontuais.

Não publique o endereço pessoal do arquivo nem credenciais no repositório. As conexões são configuradas na interface do Power BI. Esses modelos não estabelecem atualização agendada.
