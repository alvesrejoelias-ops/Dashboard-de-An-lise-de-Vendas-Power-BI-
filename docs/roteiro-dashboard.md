# Roteiro do dashboard no Power BI Desktop

## Preparação do modelo
Antes de abrir o Power BI, execute no terminal:
\`\`\`powershell
python scripts/prepare_data.py
python scripts/enrich_countries.py
python scripts/validar_dados.py --enriched
\`\`\`

## Modelo de dados
- Crie um parâmetro de texto chamado pPastaProjeto com o caminho absoluto da pasta raiz deste repositório.
- Importe data/processed/vendas_enriquecidas.csv usando powerquery/transformacao.m como consulta **Vendas**.
- Importe data/processed/dimensao_paises.csv usando powerquery/dimensao_paises.m como consulta **DimensaoPaises**.
- Relacione DimensaoPaises[Country] (1) → Vendas[Country] (*).
- Converta OrderDate em Date e InvoiceDate em Date/Time.
- Quantity deve ser inteiro; UnitPriceGBP e LineRevenueGBP devem ser decimais.
- Crie Calendario usando as expressões em dax/medidas.dax.
- Relacione Calendario[Date] (1) → Vendas[OrderDate] (*).
- Marque Calendario como tabela de datas e classifique Mes por MesNumero.

## Página 1 — Visão executiva
KPIs: Receita Bruta GBP, Pedidos, Clientes Identificados, Unidades Vendidas e Ticket Médio por Pedido GBP.

Visuais: receita por mês, receita por país e top 10 produtos.

## Página 2 — Produtos e mercados
Receita e unidades por StockCode/Description; receita por Country; filtros por ano, país e produto.

## Página 3 — Distribuição geográfica
- Receita por Region e Subregion.
- Mapa ou mapa preenchido por Country, com receita como tamanho/intensidade.
- Tabela de países com receita, pedidos e CountryISO3.
- Exiba CountryDataMatched para identificar países não associados à API.
- Não use Population como população histórica nem como denominador para calcular penetração de mercado.

## Página 4 — Comportamento temporal
Receita mensal, comparação ano contra ano somente em períodos efetivamente comparáveis e ticket médio por mês. A base termina em 09/12/2011: dezembro de 2011 é parcial; não compare esse mês como se estivesse completo.

## Página de qualidade / devoluções
Importe cancelamentos_devolucoes.csv em uma tabela separada, sem misturá-la aos KPIs de venda bruta. Não interprete esse arquivo como valor líquido financeiro de devoluções.

## Comunicação e limitações
- Identifique moeda GBP e período coberto pela fonte.
- Não mostre lucro ou margem: a base não possui custo.
- countries.dev fornece atributos geográficos sem ano de referência histórica; não os interprete como valores do período das transações.
- Documente filtros e definições de KPI em tooltip ou rodapé.
