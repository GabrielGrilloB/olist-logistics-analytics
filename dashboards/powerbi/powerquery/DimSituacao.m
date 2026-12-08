let
    Origem = #table(type table [Situacao = text, Ordem = Int64.Type], {
        {"Pontual", 0}, {"Atrasado", 1}, {"Inelegivel", 2}
    })
in
    Origem
