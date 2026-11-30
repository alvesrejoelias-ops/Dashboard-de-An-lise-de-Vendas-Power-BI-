let
    CaminhoArquivo = "data/processed/vendas.csv",
    Fonte = Csv.Document(
        File.Contents(CaminhoArquivo),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {
            {"InvoiceNo", type text}, {"StockCode", type text},
            {"Description", type text}, {"Quantity", Int64.Type},
            {"InvoiceDate", type datetime}, {"OrderDate", type date},
            {"UnitPriceGBP", Currency.Type}, {"CustomerID", Int64.Type},
            {"Country", type text}, {"LineRevenueGBP", Currency.Type}
        },
        "en-GB"
    )
in
    Tipos
