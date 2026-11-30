let
    // Crie um parâmetro de texto chamado pPastaProjeto no Power Query.
    // Informe nele o caminho absoluto da pasta raiz deste repositório.
    CaminhoArquivo = pPastaProjeto & "\data\processed\vendas_enriquecidas.csv",
    Fonte = Csv.Document(
        File.Contents(CaminhoArquivo),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {
            {"InvoiceNo", type text},
            {"StockCode", type text},
            {"Description", type text},
            {"Quantity", Int64.Type},
            {"InvoiceDate", type datetime},
            {"OrderDate", type date},
            {"UnitPriceGBP", Currency.Type},
            {"CustomerID", Int64.Type},
            {"Country", type text},
            {"LineRevenueGBP", Currency.Type},
            {"CountryISO3", type text},
            {"Region", type text},
            {"Subregion", type text},
            {"Population", Int64.Type},
            {"Capital", type text},
            {"CountryDataMatched", type logical}
        },
        "en-GB"
    )
in
    Tipos
