# Reconciliação dos indicadores no Excel

O arquivo `excel/reconciliacao-olist.xlsx` recalcula as contagens e taxas da análise exploratória com fórmulas nativas. A base usa compras de janeiro de 2017 a agosto de 2018 e a versão auditada identificada na aba Base.

## Como os dados chegam ao Excel

`python src/export_excel_inputs.py` abre o banco DuckDB em modo somente leitura, executa as views de `sql/explore_deliveries.sql` e exporta três arquivos para `data/processed/excel_inputs`.

- `base.csv` contém 1.255 combinações observadas de mês, UF e situação da entrega. Cada linha tem quantidade de pedidos, avaliações válidas e notas 1 ou 2.
- `sql_reference.csv` contém 49 referências independentes de agrupamento, com os resultados por mês, por UF e por situação de avaliação.
- `inputs.json` registra os dados tipados, os totais, a versão da fonte e o hash das consultas SQL.

A soma da base agregada é conferida com as views SQL antes da exportação. O Excel recebe contagens. As taxas de negócio são calculadas na aba Analise.

## Roteiro de leitura

| Aba | Função | Onde começar |
|---|---|---|
| Analise | Fórmulas que reagrupam a Base e calculam taxas | C6:C9 |
| Base | Contagens agregadas de entrada | B7:G1262 |
| SQL | Resultados de referência calculados pelas views | B7:K56 |
| Conferencia | Compara Excel com SQL em 202 verificações | E8:H209 e K6:K7 |
| Guia | Explica como acompanhar as fórmulas e praticar | B5:C17 |

Esta conferência valida a agregação dos indicadores. As regras por pedido, a elegibilidade e a escolha da avaliação mais recente foram verificadas na etapa anterior de Python e SQL. A base agregada permite aprender as fórmulas sem levar os identificadores dos pedidos para esta planilha pública.

## Primeiro cálculo

Selecione `Analise!C9`. A taxa usa `C8/C7`, com tratamento para denominador zero. São 6.531 atrasados divididos por 96.203 elegíveis, ou 6,79%. O total de pedidos do recorte é 99.092.

O numerador e o denominador são calculados separadamente com SOMASES. A fórmula de `Analise!E14` soma somente os pedidos do mês exibido em B14 que têm situação Atrasado.

```excel
=SUMIFS(Base!$E$8:$E$1262,Base!$B$8:$B$1262,$B14,Base!$D$8:$D$1262,"Atrasado")
```

O arquivo armazena funções em inglês. O Excel em português apresenta os nomes e separadores conforme sua configuração. O equivalente habitual para digitação em português é o seguinte.

```excel
=SOMASES(Base!$E$8:$E$1262;Base!$B$8:$B$1262;$B14;Base!$D$8:$D$1262;"Atrasado")
```

O primeiro intervalo contém quantidades. O segundo contém os meses e é comparado com B14. O terceiro contém a situação e é comparado com Atrasado. Os símbolos `$` fixam os intervalos da Base quando a fórmula é copiada para outro mês.

Para a taxa do período inteiro, somamos os atrasados e os elegíveis e depois fazemos a divisão. A média simples das taxas mensais atribuiria o mesmo peso a meses de volumes diferentes.

## Avaliações

`Analise!B71:G72` apresenta pontuais e atrasados. A cobertura divide avaliados válidos por elegíveis. O percentual de notas baixas divide notas 1 ou 2 por avaliados válidos. A planilha mantém os dois denominadores visíveis.

## Verificações e testes

As 202 comparações incluem quatro totais, quatro medidas em cada um dos 20 meses, quatro medidas em cada uma das 27 UFs e cinco medidas em cada grupo de avaliação. Contagens exigem igualdade exata. Taxas usam tolerância de 0,000000000001 para diferenças numéricas de arredondamento.

O arquivo foi recalculado no Microsoft Excel instalado. Em uma cópia de teste, foram verificados os seguintes comportamentos.

1. Aumentar uma quantidade de pedidos altera os totais e gera divergências com a referência SQL.
2. Apagar uma referência SQL gera Sem dado na comparação correspondente.
3. Informar zero nessa referência gera Diverge quando o cálculo do Excel é diferente de zero.
4. Zerar os pedidos elegíveis produz n.a. na taxa, pois o denominador é zero.
5. Restaurar as entradas recupera os totais originais e deixa as 202 comparações aprovadas.

## Atualização e limite do arquivo

O arquivo entregue é uma fotografia dos dados desta versão e possui fórmulas editáveis. Ele não tem conexão automática nem consulta Power Query incorporada.

Para renovar as entradas, execute o exportador e confira o período e a versão. Com a mesma estrutura, substitua somente os valores correspondentes da Base e do SQL, preservando as fórmulas de Analise e Conferencia. Se houver novas linhas, estados, meses ou grupos, estenda os intervalos e as comparações. O identificador da versão precisa acompanhar a troca dos dados.

Para estudar, você pode abrir o arquivo e selecionar as células citadas. Repetir a exportação e os testes é opcional, pois esta execução já foi concluída.
