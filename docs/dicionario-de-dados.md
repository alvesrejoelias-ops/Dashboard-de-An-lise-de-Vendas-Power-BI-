# Dicionário de dados

## Granularidade

Uma linha representa um pedido simplificado contendo um único produto. A base é sintética, contém 60 linhas e cobre datas de 2025. Não deve ser apresentada como dado real de uma organização.

| Campo | Tipo esperado | Descrição | Regra |
|---|---|---|---|
| SaleID | Texto | Identificador único do pedido | Não nulo e sem duplicidade |
| OrderDate | Data | Data do pedido | Ano de referência: 2025 |
| CustomerID | Texto | Identificador fictício do cliente | Não nulo |
| Region | Texto | Região geográfica | Categoria |
| State | Texto | UF associada à região | Sigla de estado |
| Channel | Texto | Canal de venda | Loja física, E-commerce ou Marketplace |
| Product | Texto | Produto vendido | Categoria de produto |
| Category | Texto | Categoria comercial | Tecnologia, Acessórios ou Móveis |
| Quantity | Inteiro | Unidades no pedido | Maior que zero |
| UnitPrice | Decimal/moeda | Preço unitário antes do desconto | Maior que zero |
| UnitCost | Decimal/moeda | Custo unitário | Maior ou igual a zero |
| DiscountPct | Percentual | Desconto aplicado | Entre 0% e 20% |

## Regras de negócio

- Receita bruta = Quantity × UnitPrice.
- Desconto concedido = Quantity × UnitPrice × DiscountPct.
- Receita líquida = receita bruta − desconto concedido.
- Custo total = Quantity × UnitCost.
- Lucro = receita líquida − custo total.
- Margem = lucro ÷ receita líquida.
- Ticket médio = receita líquida ÷ número de pedidos.

Os valores financeiros são expressos em reais (R$) para fins didáticos. A base não possui devoluções, impostos, frete ou cancelamentos.
