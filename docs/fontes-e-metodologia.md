# Fontes e metodologia

## 1. Dados transacionais — UCI Online Retail

O conjunto Online Retail foi publicado no UCI Machine Learning Repository e contém transações de varejo online entre dezembro de 2010 e dezembro de 2011. Referência: Chen, D. (2015), DOI https://doi.org/10.24432/C5BW33. A página da fonte informa licença CC BY 4.0.

O pipeline mantém linhas com identificadores de cliente ausentes, pois elas ainda representam vendas. Faturas cujo número começa com C, quantidades não positivas e preços não positivos são separadas do conjunto principal para inspeção. Receita da linha = quantidade × preço unitário em GBP. O conjunto não possui custo, portanto não permite calcular lucro ou margem.

## 2. Contexto geográfico — REST Countries API v3.1

Endpoint consultado: https://restcountries.com/v3.1/all?fields=name,cca3,region,subregion,population,capital

Campos utilizados:
- nome comum do país para correspondência com Country;
- cca3 como código ISO 3166-1 alpha-3;
- region e subregion para segmentação geográfica;
- population e capital como atributos de contexto.

A integração usa o endpoint público v3.1 e não configura chave de acesso. O script usa timeout, tentativas limitadas e validação básica do formato JSON.

### Correspondência e qualidade
A correspondência é feita por nome normalizado (minúsculas, remoção de acentos e espaços repetidos), com aliases explícitos para EIRE, USA, RSA e Czech Republic. Países não encontrados não são descartados: permanecem na dimensão com CountryDataMatched = false e atributos ausentes. A contagem de correspondências e os nomes não encontrados são registrados em reports/country_enrichment_report.json.

### Limitação temporal
A população retornada pela API representa o valor mais recente disponível no momento da consulta. Ela não é uma estimativa para 2010–2011 e não deve ser usada como denominador histórico ou para inferir participação de mercado daquele período. Região, sub-região e capital são usadas somente como contexto geográfico.

## 3. Reprodutibilidade
Execute primeiro scripts/prepare_data.py e depois scripts/enrich_countries.py. Os CSVs gerados ficam em data/processed/ e são ignorados pelo Git para evitar versionar arquivos de dados derivados e grandes.
