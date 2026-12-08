let
    Origem = #table(type table [FaixaID = Int64.Type, Faixa = text], {
        {0, "Pontual"}, {1, "1 a 3 dias"}, {2, "4 a 7 dias"},
        {3, "8 a 14 dias"}, {4, "15+ dias"}, {5, "Inelegivel"}
    })
in
    Origem
