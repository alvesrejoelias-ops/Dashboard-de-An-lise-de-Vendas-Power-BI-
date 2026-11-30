# Dicionário de dados — UCI Online Retail + countries.dev

Uma linha da tabela Vendas corresponde a um item registrado em uma fatura. O pipeline exclui faturas iniciadas por C, quantidades não positivas e preços não positivos. Esses registros são separados para inspeção.

| Campo | Tipo | Definição | Observações |
|---|---|---|---|
| InvoiceNo | Texto | Identificador da fatura | Pode conter prefixos. |
| StockCode | Texto | Código do item | Preservado como texto. |
| Description | Texto | Descrição do item | Pode estar ausente na fonte. |
| Quantity | Inteiro | Quantidade da linha | Venda válida tem quantidade positiva. |
| InvoiceDate | Data/hora | Data e hora da fatura | Valor original da fonte. |
| OrderDate | Data | Data sem horário para calendário | Derivada de InvoiceDate. |
| UnitPriceGBP | Decimal | Preço unitário em GBP | Moeda original da base. |
| CustomerID | Inteiro anulável | Identificador de cliente | Nulo não vira cliente fictício. |
| Country | Texto | País da fatura | Chave de relacionamento entre as tabelas. |
| LineRevenueGBP | Decimal | Quantity × UnitPriceGBP | Receita bruta da linha; não é lucro. |
| CountryISO3 | Texto | Código ISO 3166-1 alpha-3 | Derivado do campo alpha3Code de countries.dev. |
| Region | Texto | Região geográfica | Atributo fornecido por countries.dev. |
| Subregion | Texto | Sub-região geográfica | Atributo fornecido por countries.dev. |
| Population | Inteiro anulável | Valor de população fornecido pela API | A API não informa ano de referência; não usar como população histórica de 2010–2011. |
| Capital | Texto | Capital informada pela API | Pode ficar vazia quando não houver correspondência. |
| CountryDataMatched | Booleano | Indica correspondência com a API | False significa país não localizado; a linha de venda é mantida. |

## Regras
- Receita bruta: soma de LineRevenueGBP.
- Pedidos: contagem distinta de InvoiceNo.
- Clientes identificados: contagem distinta de CustomerID não nulo.
- Ticket médio: receita bruta / pedidos.
- A fonte não contém custo; não é possível calcular margem ou lucro.
- Cancelamentos e quantidades negativas são exportados separadamente.
- A dimensão de países contém uma linha por país não vazio presente na base de vendas.
- O relacionamento no Power BI é DimensaoPaises[Country] (1) → Vendas[Country] (*).

## Fontes
- Chen, D. (2015). Online Retail. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5BW33. Licença CC BY 4.0.
- countries.dev: https://countries.dev/docs. API pública sem chave; documentação declara dados abertos baseados em GeoNames, sob CC BY 4.0.
