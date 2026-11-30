let
    Fonte = Csv.Document(
        File.Contents("C:\\CAMINHO\\DO\\PROJETO\\data\\vendas.csv"),
        [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {
            {"SaleID", type text},
            {"OrderDate", type date},
            {"CustomerID", type text},
            {"Region", type text},
            {"State", type text},
            {"Channel", type text},
            {"Product", type text},
            {"Category", type text},
            {"Quantity", Int64.Type},
            {"UnitPrice", Currency.Type},
            {"UnitCost", Currency.Type},
            {"DiscountPct", Percentage.Type}
        },
        "en-US"
    )
in
    Tipos
