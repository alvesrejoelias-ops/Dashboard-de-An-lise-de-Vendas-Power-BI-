# Dashboard de análise de vendas — Power BI

Projeto de análise comercial com dados públicos reais do conjunto **Online Retail** (UCI). O pipeline prepara as transações com Python e enriquece os países por meio da API pública **countries.dev**.

## O que o projeto entrega

- Pipeline Python para baixar, preparar e validar os dados reais.
- Integração com API geográfica sem chave de autenticação.
- Modelo semântico Power BI com tabelas, relacionamentos, calendário e medidas DAX.
- Relatório PBIP com quatro páginas e visuais vinculados ao modelo.
- Testes automatizados e validação ponta a ponta no GitHub Actions.

## Páginas

1. **Visão Executiva:** receita bruta, pedidos, clientes, ticket médio, evolução mensal, produto e região.
2. **Produtos e Desempenho:** produtos únicos, unidades, receita por produto e tabela detalhada.
3. **Análise Geográfica:** receita por região, países, códigos ISO-3 e correspondência da API.
4. **Evolução Temporal:** receita e pedidos por mês, comparação anual, YoY e acumulado no ano.

## Fontes e licenças

- **Vendas:** Chen, D. (2015). Online Retail. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5BW33. Licença CC BY 4.0. A base cobre 01/12/2010 a 09/12/2011; dezembro de 2011 é parcial.
- **Geografia:** countries.dev, API pública de países. Endpoint: https://countries.dev/countries?fields=name,alpha3Code,region,subregion,population,capital,altSpellings. Consulte https://countries.dev/docs e docs/fontes-e-metodologia.md.

## Preparar os dados no Windows PowerShell

Na pasta raiz:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/prepare_data.py
python scripts/enrich_countries.py
python scripts/validar_dados.py --enriched
python -m pytest -q
python scripts/validar_projeto_powerbi.py
```

Os CSVs são gerados localmente e não são versionados no Git. O workflow **Validar pipeline de dados reais** disponibiliza os CSVs e relatórios como artefato do GitHub Actions por 14 dias.

## Abrir o relatório

1. Execute o pipeline para gerar `vendas_enriquecidas.csv` e `dimensao_paises.csv`.
2. Abra `powerbi/DashboardVendas.pbip` no Power BI Desktop.
3. Na primeira abertura, edite o parâmetro `pPastaProjeto` em **Transformar dados > Gerenciar parâmetros**. Informe o caminho absoluto da pasta raiz deste repositório, sem barra invertida no final.
4. Selecione **Fechar e aplicar** e depois **Atualizar**.
5. Confira os quatro separadores e salve o projeto. Para gerar uma cópia binária, use **Arquivo > Salvar como > PBIX**.

O PBIP contém as definições editáveis do relatório e do modelo semântico. O arquivo binário PBIX só pode ser gerado pelo Power BI Desktop depois da atualização local dos dados. O parâmetro de caminho é específico de cada computador e não deve conter um caminho pessoal versionado.

## Tecnologias

Python, pandas, requests, openpyxl, pytest, GitHub Actions, Power BI Desktop, Power Query, DAX, PBIP, PBIR e TMDL.

## Regras e limitações

- A métrica financeira é **receita bruta em GBP**, não lucro.
- A base não contém custo; portanto não permite calcular lucro ou margem.
- Clientes sem CustomerID permanecem nos indicadores de vendas, mas não entram na contagem de clientes identificados.
- Cancelamentos e quantidades/preços não positivos são separados e não são subtraídos automaticamente para produzir receita líquida.
- Países não associados à API permanecem identificados como não correspondentes.
- Population não tem ano histórico de referência na API e não deve ser interpretada como população de 2010–2011.
- Dezembro de 2011 termina em 09/12 e é parcial.

**Status:** pipeline, integração API, validações, modelo PBIP e estrutura visual de quatro páginas implementados. Abertura, atualização de dados e revisão visual final precisam ser confirmadas no Power BI Desktop.
