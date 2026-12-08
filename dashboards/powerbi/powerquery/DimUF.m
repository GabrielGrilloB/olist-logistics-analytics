let
    Origem = Table.Sort(
        Table.Distinct(Table.SelectColumns(FatoPedidos, {"UF"})),
        {{"UF", Order.Ascending}}
    )
in
    Origem
