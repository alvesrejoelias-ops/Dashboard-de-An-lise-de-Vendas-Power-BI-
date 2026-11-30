# Dashboard de análise de vendas — Power BI

Projeto de análise comercial com dados públicos reais do conjunto **Online Retail**, publicado pelo UCI Machine Learning Repository. O pipeline prepara a base de transações e a enriquece com contexto geográfico de países obtido pela **REST Countries API v3.1**.

## Perguntas de negócio
- Como receita bruta e pedidos evoluem ao longo do tempo?
- Quais países e produtos concentram a maior receita?
- Como variam ticket médio e clientes identificados?
- Como a receita se distribui por região e sub-região?
- Quais países da base não puderam ser associados à dimensão geográfica?

## Fontes e licenças
- **Vendas:** Chen, D. (2015). Online Retail. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5BW33. Licença CC BY 4.0. A base contém transações de dezembro de 2010 a dezembro de 2011.
- **Geografia:** REST Countries API v3.1, serviço público de consulta de informações de países. Endpoint: https://restcountries.com/v3.1/all?fields=name,cca3,region,subregion,population,capital. Consulte https://restcountries.com/ e docs/fontes-e-metodologia.md.

## Pipeline
1. Baixe a planilha UCI (o script baixa automaticamente se não existir).
2. Valide os campos e tipos; separe cancelamentos e linhas que não representam venda válida.
3. Calcule a receita bruta por linha e exporte os CSVs.
4. Consulte a REST Countries API para obter códigos ISO-3, região, sub-região, população e capital.
5. Gere a tabela de vendas enriquecida, a dimensão de países e os relatórios de qualidade.
6. Valide os arquivos produzidos e importe as tabelas no Power BI.

## Tecnologias
Python 3.10+, pandas, requests, openpyxl, Power BI Desktop, DAX, Power Query, pytest e GitHub Actions.

## Estrutura
- scripts/prepare_data.py — download e preparação da base UCI.
- scripts/enrich_countries.py — integração com REST Countries API.
- scripts/validar_dados.py — validação dos contratos dos CSVs de vendas e geografia.
- data/processed/vendas.csv — vendas preparadas.
- data/processed/vendas_enriquecidas.csv — vendas com atributos geográficos.
- data/processed/dimensao_paises.csv — dimensão de países para relacionamento no Power BI.
- dax/medidas.dax — medidas e calendário.
- powerquery/transformacao.m — tipagem da tabela de vendas.
- docs/dicionario-de-dados.md — campos e regras.
- docs/fontes-e-metodologia.md — fontes, limitações e tratamento.
- docs/roteiro-dashboard.md — páginas, modelo e visuais.

## Preparação no Windows PowerShell
\`\`\`powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python scripts/prepare_data.py
python scripts/enrich_countries.py
python scripts/validar_dados.py --enriched
python -m pytest -q
\`\`\`

Para usar um XLSX já baixado:
\`\`\`powershell
python scripts/prepare_data.py --input "data/raw/Online Retail.xlsx"
\`\`\`

Para enriquecer um CSV de vendas específico:
\`\`\`powershell
python scripts/enrich_countries.py --input "data/processed/vendas.csv"
\`\`\`

## Modelo no Power BI
Os CSVs são gerados localmente e não ficam versionados no Git. Depois de executar o pipeline:

1. Abra **Transformar dados** no Power BI Desktop.
2. No Power Query, crie um parâmetro de texto chamado pPastaProjeto.
3. Defina o valor do parâmetro como o caminho absoluto da pasta raiz deste repositório (a pasta que contém README.md).
4. Crie uma consulta em branco para **Vendas**, cole o conteúdo de powerquery/transformacao.m no Editor Avançado.
5. Crie outra consulta em branco para **DimensaoPaises**, cole powerquery/dimensao_paises.m no Editor Avançado.
6. Relacione DimensaoPaises[Country] (1) com Vendas[Country] (*).
7. Crie a tabela Calendario usando as expressões de dax/medidas.dax, marque-a como tabela de datas e relacione Calendario[Date] a Vendas[OrderDate].
8. Classifique Calendario[Mes] por Calendario[MesNumero].

O parâmetro evita caminhos relativos frágeis e mantém as duas consultas apontando para a mesma pasta local.

A população retornada pela API é o dado mais recente disponível, não uma estimativa histórica de 2010–2011. Use-a apenas como contexto atual do país, nunca como população no momento da venda. Países sem correspondência permanecem na dimensão com CountryDataMatched = false; não são descartados.

O PBIX não é gerado pelo Python e só deve ser adicionado após ser montado e revisado manualmente.

## Regras e limitações
- A análise é de receita bruta em GBP, não lucro.
- O conjunto não contém custo; não calcule margem.
- Clientes sem CustomerID continuam nos KPIs de venda, mas não entram na contagem de clientes identificados.
- Cancelamentos e quantidades negativas são separados e não são subtraídos automaticamente para produzir receita líquida.
- Linhas sem país continuam na tabela de vendas, mas não recebem atributos geográficos.
- A API de países fornece atributos geográficos de contexto; não fornece dados de vendas, população histórica ou indicadores econômicos para o período transacional.

**Status:** pipeline Python, enriquecimento, validação, testes automatizados e especificação do dashboard implementados. A construção e validação visual do PBIX ainda dependem do Power BI Desktop.
