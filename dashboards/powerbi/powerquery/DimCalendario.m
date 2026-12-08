let
    Datas = List.Dates(#date(2017, 1, 1), Duration.Days(#date(2018, 9, 1) - #date(2017, 1, 1)), #duration(1, 0, 0, 0)),
    Base = Table.FromList(Datas, Splitter.SplitByNothing(), {"Data"}, null, ExtraValues.Error),
    Tipos = Table.TransformColumnTypes(Base, {{"Data", type date}}),
    Ano = Table.AddColumn(Tipos, "Ano", each Date.Year([Data]), Int64.Type),
    MesNumero = Table.AddColumn(Ano, "MesNumero", each Date.Month([Data]), Int64.Type),
    AnoMesOrdem = Table.AddColumn(MesNumero, "AnoMesOrdem", each [Ano] * 100 + [MesNumero], Int64.Type),
    AnoMes = Table.AddColumn(AnoMesOrdem, "AnoMes", each Date.ToText([Data], "yyyy-MM", "pt-BR"), type text),
    Mes = Table.AddColumn(AnoMes, "Mes", each Date.ToText([Data], "MMM", "pt-BR"), type text)
in
    Mes
