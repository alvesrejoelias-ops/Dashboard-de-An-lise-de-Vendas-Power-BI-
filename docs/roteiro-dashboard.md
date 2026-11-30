# Roteiro do dashboard no Power BI Desktop

## Modelo
- Importe data/processed/vendas.csv como Vendas.
- Converta OrderDate em Date e InvoiceDate em Date/Time.
- Quantity deve ser inteiro; UnitPriceGBP e LineRevenueGBP devem ser decimais.
- Crie Calendario usando dax/medidas.dax.
- Relacione Calendario[Date] (1) com Vendas[OrderDate] (*).
- Marque Calendario como tabela de datas e classifique Mes por MesNumero.

## Página 1 — Visão executiva
KPIs: Receita Bruta GBP, Pedidos, Clientes Identificados, Unidades Vendidas e Ticket Médio por Pedido GBP.
Visuais: receita por mês, receita por país e top 10 produtos.

## Página 2 — Produtos e mercados
Receita e unidades por StockCode/Description; receita por Country; filtros por ano, país e produto.

## Página 3 — Comportamento temporal
Receita mensal, comparação ano contra ano quando existirem períodos comparáveis e ticket médio por mês.

## Página de qualidade / devoluções
Importe cancelamentos_devolucoes.csv em uma tabela separada, sem misturá-la aos KPIs de venda bruta. Não interprete esse arquivo como valor líquido financeiro de devoluções.

## Comunicação
- Identifique moeda GBP e período coberto pela fonte.
- Não mostre lucro ou margem: a base não possui custo.
- Documente filtros e definições de KPI em tooltip ou rodapé.
