let
    // Use o mesmo parâmetro de texto pPastaProjeto da consulta Vendas.
    CaminhoArquivo = pPastaProjeto & "\data\processed\dimensao_paises.csv",
    Fonte = Csv.Document(
        File.Contents(CaminhoArquivo),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {
            {"Country", type text},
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
