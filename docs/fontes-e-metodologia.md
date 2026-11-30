# Fontes e metodologia

## Base transacional

Chen, D. (2015). Online Retail. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5BW33. Licença CC BY 4.0. O intervalo é de 01/12/2010 a 09/12/2011; dezembro de 2011 é parcial.

O pipeline conserva uma linha por item de fatura. Faturas de cancelamento (InvoiceNo iniciado por C), quantidades não positivas e preços unitários não positivos são exportados separadamente em `cancelamentos_devolucoes.csv`; não são automaticamente convertidos em receita líquida. Linhas duplicadas da fonte não são removidas sem regra de negócio comprovada.

## Enriquecimento geográfico

A dimensão usa o endpoint público countries.dev sem chave. Os nomes são normalizados e confrontados com nome comum, grafias alternativas e aliases explícitos. O Reino Unido recebe fallback ISO-3 GBR. Países não identificados permanecem na base, com CountryDataMatched = false.

A população recebida não tem ano histórico de referência na API; não é usada para inferir população durante 2010–2011.

## Métricas

- Receita Bruta GBP = soma de Quantity × UnitPriceGBP, arredondada por linha conforme o pipeline.
- Pedidos = contagem distinta de InvoiceNo.
- Clientes identificados = CustomerID distinto e não nulo.
- Ticket médio por pedido = receita bruta / pedidos.
- A fonte não contém custo; lucro e margem não são calculáveis.

## Modelo Power BI

O modelo semântico PBIP usa tabelas Vendas, DimensaoPaises, Calendario e Medidas. O relatório PBIR contém quatro páginas. As definições TMDL usam o parâmetro local `pPastaProjeto`, que deve ser configurado pelo usuário no Power BI Desktop.
