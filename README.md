# Dashboard de análise de vendas — Power BI

Projeto de análise comercial com dados públicos reais do conjunto **Online Retail**, publicado pelo UCI Machine Learning Repository. O pipeline transforma a planilha original em uma tabela pronta para o Power BI e separa cancelamentos/linhas negativas da análise de vendas.

## Perguntas de negócio
- Como receita bruta e pedidos evoluem ao longo do tempo?
- Quais países e produtos concentram a maior receita?
- Como variam ticket médio e clientes identificados?
- Qual o volume de registros associado a cancelamentos e quantidades negativas?

## Fonte e licença
Chen, D. (2015). Online Retail. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5BW33. Licença CC BY 4.0. A base contém transações de varejo online de dezembro de 2010 a dezembro de 2011. Consulte docs/dicionario-de-dados.md.

## Pipeline
1. Baixe a planilha UCI (o script baixa automaticamente se não existir).
2. Valide campos e tipos.
3. Separe vendas de cancelamentos/devoluções.
4. Calcule receita bruta por linha.
5. Exporte CSVs e relatório de qualidade.
6. Importe o CSV no Power BI e construa as páginas conforme a especificação.

## Tecnologias
Python 3.10+, pandas, openpyxl, Power BI Desktop, DAX, Power Query, pytest e GitHub Actions.

## Estrutura
- scripts/prepare_data.py — download e preparação.
- data/processed/vendas.csv — tabela para o Power BI (gerada localmente).
- data/processed/cancelamentos_devolucoes.csv — linhas separadas da venda válida.
- dax/medidas.dax — medidas e calendário.
- powerquery/transformacao.m — tipagem de importação.
- docs/dicionario-de-dados.md — regras e unidades.
- docs/roteiro-dashboard.md — páginas e visuais.
- reports/quality_report.json — relatório gerado.

## Preparação no Windows PowerShell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/prepare_data.py

Para usar um XLSX que já foi baixado:
python scripts/prepare_data.py --input "data/raw/Online Retail.xlsx"

## Montar o relatório
1. Abra Power BI Desktop.
2. Importe data/processed/vendas.csv.
3. Aplique os tipos descritos no dicionário de dados.
4. Crie a tabela Calendario com dax/medidas.dax.
5. Configure o relacionamento de datas.
6. Construa as páginas conforme docs/roteiro-dashboard.md.
7. Salve o PBIX como powerbi/dashboard_vendas.pbix.

O PBIX não é gerado pelo Python e só deve ser adicionado após ser montado e revisado manualmente.

## Testes
python -m pytest -q

Os testes usam pequenos DataFrames em memória; não precisam baixar a base real.

## Regras e limitações
- A análise é de receita bruta em GBP, não lucro.
- O conjunto não contém custo; não calcule margem.
- Clientes sem CustomerID continuam nos KPIs de venda, mas não entram na contagem de clientes identificados.
- Cancelamentos e quantidades negativas são separados e não são subtraídos automaticamente para produzir receita líquida.

**Status:** preparação de dados, medidas DAX e roteiro implementados. O PBIX ainda depende da construção no Power BI Desktop.
