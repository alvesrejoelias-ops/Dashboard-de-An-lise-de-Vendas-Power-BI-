# Roteiro e especificação do relatório Power BI

O relatório está versionado como projeto PBIP em `powerbi/DashboardVendas.pbip`. As páginas e visuais estão em PBIR; o modelo semântico e as consultas estão em TMDL.

## Modelo semântico

- **Vendas:** tabela fato, uma linha por item de fatura, receita bruta em GBP.
- **DimensaoPaises:** dimensão com uma linha por país presente em Vendas.
- **Calendario:** calendário contínuo, de 1º de janeiro do ano inicial ao último dia do ano final coberto pela fonte.
- **Medidas:** medidas DAX financeiras, comerciais, geográficas e temporais.
- **Relacionamentos:** DimensaoPaises[Country] (1) → Vendas[Country] (*); Calendario[Date] (1) → Vendas[OrderDate] (*).

O parâmetro `pPastaProjeto` deve apontar para a pasta raiz do repositório, sem barra invertida ao final. Não inclua a pasta `powerbi` no parâmetro.

## Página 1 — Visão Executiva

Cartões: Receita Bruta GBP, Pedidos, Clientes Identificados e Ticket Médio por Pedido GBP. Linha: Receita Bruta GBP por Calendario[MesAno]. Barras: Receita Bruta GBP por Vendas[Description], em ordem decrescente. Segmentadores: Ano e País. Tabela de apoio: Region, Receita Bruta GBP e Pedidos.

## Página 2 — Produtos e Desempenho

Cartões: Produtos Únicos e Unidades Vendidas. Barras: receita por Description, ordenada da maior para a menor. Tabela: StockCode, Description, Unidades Vendidas e Receita Bruta GBP. Segmentadores: Ano e País. O gráfico apresenta o ranking completo ordenado; não afirma estar limitado ao Top 10.

## Página 3 — Análise Geográfica

Cartões: Linhas sem Correspondência Geográfica e Países com Dados Geográficos. Barras: Receita Bruta GBP por Region. Tabela: Country, CountryISO3, Region, CountryDataMatched e Receita Bruta GBP. Segmentador: Region.

A população fornecida por countries.dev não tem ano histórico de referência e não é usada para calcular penetração ou participação histórica de mercado.

## Página 4 — Evolução Temporal

Cartões: Receita Ano Anterior GBP, Variação de Receita YoY, Receita Acumulada no Ano GBP e Pedidos. Linha: receita mensal. Colunas: pedidos por mês. Tabela: AnoMes, receita, receita ano anterior, variação YoY e pedidos. Segmentador: Ano.

A fonte termina em 09/12/2011. Dezembro de 2011 é parcial; não deve ser comparado como se estivesse completo.

## Formatação

Tela 16:9 (1280 × 720), tema claro, fundo neutro, azul como cor principal, verde-petróleo como cor secundária, cartões acima dos gráficos, títulos explícitos, filtros por período e geografia e cruzamento de filtros habilitado. Moeda em GBP.

## Atualizar

Na raiz do repositório:

```powershell
python scripts/prepare_data.py
python scripts/enrich_countries.py
python scripts/validar_dados.py --enriched
```

Abra `powerbi/DashboardVendas.pbip`, altere o parâmetro local `pPastaProjeto`, selecione Fechar e Aplicar e atualize o modelo.

## Limitações

O PBIP/PBIR/TMDL é a fonte editável do relatório. A renderização final, o refresh no Windows e a exportação de um PBIX binário dependem do Power BI Desktop e precisam de confirmação local.
