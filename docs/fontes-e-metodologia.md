# Fontes e metodologia

## 1. Dados transacionais — UCI Online Retail

O conjunto Online Retail foi publicado no UCI Machine Learning Repository e contém transações de varejo online entre dezembro de 2010 e dezembro de 2011. Referência: Chen, D. (2015), DOI https://doi.org/10.24432/C5BW33. A página da fonte informa licença CC BY 4.0.

O pipeline mantém linhas com identificadores de cliente ou país ausentes, pois elas ainda podem representar vendas válidas. Faturas cujo número começa com C, quantidades não positivas e preços não positivos são separadas do conjunto principal para inspeção. Linhas com campos essenciais inválidos, como fatura, código do produto, data, quantidade inteira ou preço numérico finito, são excluídas e contabilizadas no relatório de qualidade.

Receita da linha = quantidade × preço unitário em GBP, arredondada para duas casas decimais. O conjunto não possui custo, portanto não permite calcular lucro ou margem. Linhas repetidas não são removidas automaticamente: cada registro da fonte é preservado, evitando deduplicação arbitrária de transações.

## 2. Contexto geográfico — REST Countries API v3.1

Endpoint consultado: https://restcountries.com/v3.1/all?fields=name,cca3,region,subregion,population,capital

Campos utilizados:
- nome comum do país para correspondência com Country;
- cca3 como código ISO 3166-1 alpha-3;
- region e subregion para segmentação geográfica;
- population e capital como atributos de contexto.

A integração usa o endpoint público v3.1 e não configura chave de acesso. O script usa timeout, tentativas limitadas, validação do formato JSON e ignora entradas malformadas sem interromper a construção da dimensão.

### Correspondência e qualidade

A correspondência é feita por nome normalizado (minúsculas, remoção de acentos e espaços repetidos), com aliases explícitos para EIRE, USA, RSA e Czech Republic. Países não encontrados não são descartados: permanecem na dimensão com CountryDataMatched = false e atributos ausentes. Linhas sem país continuam na tabela transacional, mas não são atribuídas artificialmente a uma região.

A contagem de correspondências, países não encontrados e linhas sem país é registrada em reports/country_enrichment_report.json. O validador verifica que o enriquecimento não alterou a quantidade de linhas, que cada país possui uma única linha na dimensão e que a correspondência é consistente entre fatos e dimensão.

### Limitação temporal

A população retornada pela API representa o valor mais recente disponível no momento da consulta. Ela não é uma estimativa para 2010–2011 e não deve ser usada como denominador histórico ou para inferir participação de mercado daquele período. Região, sub-região e capital são usadas somente como contexto geográfico atual.

## 3. Reprodutibilidade e validação

Execute scripts/prepare_data.py, depois scripts/enrich_countries.py e, por último, scripts/validar_dados.py --enriched. Os testes unitários são executados com python -m pytest -q. O GitHub Actions executa os testes e uma validação de pipeline que baixa a fonte UCI, consulta a API e verifica os arquivos CSV resultantes.

Os CSVs gerados ficam em data/processed/ e são ignorados pelo Git para evitar versionar arquivos derivados e grandes.
