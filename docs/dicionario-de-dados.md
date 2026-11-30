# Dicionário de dados — UCI Online Retail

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
| Country | Texto | País da fatura | País da base original. |
| LineRevenueGBP | Decimal | Quantity × UnitPriceGBP | Receita bruta da linha; não é lucro. |

## Regras
- Receita bruta: soma de LineRevenueGBP.
- Pedidos: contagem distinta de InvoiceNo.
- Clientes identificados: contagem distinta de CustomerID não nulo.
- Ticket médio: receita bruta / pedidos.
- A fonte não contém custo; não é possível calcular margem ou lucro.
- Cancelamentos e quantidades negativas são exportados separadamente.

## Fonte
Chen, D. (2015). Online Retail. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5BW33. Licença CC BY 4.0.
