# Abrir e atualizar o DashboardVendas

## 1. Preparar os dados

No PowerShell, na pasta raiz do repositório:

```powershell
python -m pip install -r requirements.txt
python scripts/prepare_data.py
python scripts/enrich_countries.py
python scripts/validar_dados.py --enriched
```

Devem existir `data/processed/vendas_enriquecidas.csv` e `data/processed/dimensao_paises.csv`.

## 2. Abrir o projeto

Abra `powerbi/DashboardVendas.pbip` com uma versão atualizada do Power BI Desktop com suporte a PBIP e PBIR.

## 3. Configurar o caminho local

Na primeira abertura:
1. Acesse **Transformar dados > Gerenciar parâmetros**.
2. Selecione `pPastaProjeto`.
3. Informe o caminho absoluto da pasta raiz do repositório, sem incluir `powerbi` e sem barra invertida no final.
4. Confirme, selecione **Fechar e aplicar** e aguarde a carga.

Exemplo de formato: `C:\Projetos\Dashboard-de-Analise-de-Vendas-Power-BI`.

## 4. Conferir

- Verifique se Vendas, DimensaoPaises, Calendario e Medidas aparecem no modelo.
- Confira os relacionamentos de País e Data.
- Verifique as quatro páginas: Visão Executiva, Produtos e Desempenho, Análise Geográfica e Evolução Temporal.
- Confira os filtros, totais e a formatação GBP.
- Na página geográfica, confirme que países não associados permanecem visíveis como não correspondentes.

## 5. Salvar

Salve o projeto PBIP para manter a versão editável em texto. Para obter uma cópia binária, use **Arquivo > Salvar como > PBIX** no Power BI Desktop. O PBIX está ignorado pelo Git para evitar versionar arquivos binários.

## Cuidados analíticos

- Não apresente receita bruta como lucro.
- Não estime margem sem dados de custo.
- Não trate Population da API como população histórica de 2010–2011.
- Dezembro de 2011 termina no dia 09.
