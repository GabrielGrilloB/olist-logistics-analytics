let
    // Substitua pelo endereço HTTPS do CSV fornecido pela importação autorizada.
    UrlCSV = "SUBSTITUA_PELA_URL_DO_CSV_IMPORTADO",
    Origem = Csv.Document(Web.Contents(UrlCSV), [Delimiter = ",", Columns = 14, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalhos = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalhos, {
        {"PedidoID", type text}, {"DataCompra", type date},
        {"DataPrevista", type date}, {"DataEntrega", type date},
        {"UF", type text}, {"StatusPedido", type text},
        {"Elegivel", Int64.Type}, {"Atrasado", Int64.Type},
        {"DiasAtraso", Int64.Type}, {"Nota", Int64.Type},
        {"AvaliacaoValida", Int64.Type}, {"NotaBaixa", Int64.Type},
        {"Situacao", type text}, {"FaixaID", Int64.Type}
    }, "en-US")
in
    Tipos
