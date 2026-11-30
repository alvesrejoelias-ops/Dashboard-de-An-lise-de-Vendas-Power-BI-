# Dicionário de dados — UCI Online Retail + REST Countries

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
| CountryISO3 | Texto | Código ISO 3166-1 alpha-3 | Obtido pela REST Countries API. |
| Region | Texto | Região geográfica | Atributo atual do país. |
| Subregion | Texto | Sub-região geográfica | Atributo atual do país. |
| Population | Inteiro anulável | População mais recente retornada pela API | Não representa a população histórica de 2010–2011. |
| Capital | Texto | Capital informada pela API | Pode ficar vazia quando não houver correspondência. |
| CountryDataMatched | Booleano | Indica correspondência com a API | False significa país não localizado; a linha de venda é mantida. |

## Regras
- Receita bruta: soma de LineRevenueGBP.
- Pedidos: contagem distinta de InvoiceNo.
- Clientes identificados: contagem distinta de CustomerID não nulo.
- Ticket médio: receita bruta / pedidos.
- A fonte não contém custo; não é possível calcular margem ou lucro.
- Cancelamentos e quantidades negativas são exportados separadamente.
- A dimensão de países contém uma linha por país presente na base de vendas.
- O relacionamento no Power BI é DimensaoPaises[Country] (1) → Vendas[Country] (*).

## Fontes
- Chen, D. (2015). Online Retail. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5BW33. Licença CC BY 4.0.
- REST Countries API v3.1: https://restcountries.com/. Campos utilizados: name, cca3, region, subregion, population e capital. A população é contextual e atual, não histórica.
