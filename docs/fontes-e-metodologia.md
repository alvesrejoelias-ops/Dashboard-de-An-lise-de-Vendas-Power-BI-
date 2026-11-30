# Fontes e metodologia

## 1. Dados transacionais — UCI Online Retail

O conjunto Online Retail foi publicado no UCI Machine Learning Repository e contém transações de varejo online de 01/12/2010 a 09/12/2011. Dezembro de 2011 está incompleto e não deve ser comparado como mês fechado com dezembro de 2010. Referência: Chen, D. (2015), DOI https://doi.org/10.24432/C5BW33. A página da fonte informa licença CC BY 4.0.

O pipeline mantém linhas com identificadores de cliente ou país ausentes, pois elas ainda podem representar vendas válidas. Faturas cujo número começa com C, quantidades não positivas e preços não positivos são separadas do conjunto principal para inspeção. Linhas com campos essenciais inválidos, como fatura, código do produto, data, quantidade inteira ou preço numérico finito, são excluídas e contabilizadas no relatório de qualidade.

Receita da linha = quantidade × preço unitário em GBP, arredondada para duas casas decimais. O conjunto não possui custo, portanto não permite calcular lucro ou margem. Linhas repetidas não são removidas automaticamente: cada registro da fonte é preservado, evitando deduplicação arbitrária de transações.

## 2. Contexto geográfico — countries.dev

Endpoint consultado: https://countries.dev/countries?fields=name,alpha3Code,region,subregion,population,capital

A API retorna uma lista de países em JSON. O script utiliza os seguintes campos:
- name: nome comum utilizado para correspondência com Country;
- alpha3Code: código ISO 3166-1 alpha-3;
- region e subregion: atributos geográficos;
- population e capital: atributos complementares de contexto.

A documentação oficial informa que countries.dev não exige chave de API nem cadastro e que os dados abertos de países são baseados no GeoNames, sob licença CC BY 4.0. Referências:
- https://countries.dev/docs
- https://countries.dev/docs/authentication
- https://countries.dev/docs/api/countries
- https://countries.dev/docs/response-format

A API possui proteção contra abuso; portanto, a ausência de chave não deve ser interpretada como garantia contratual de disponibilidade irrestrita.

### Correspondência e qualidade

A correspondência é feita por nome normalizado (minúsculas, remoção de acentos e espaços repetidos), usando os nomes alternativos fornecidos pela API e aliases explícitos para EIRE, USA, United States, RSA e Côte d'Ivoire. Para United Kingdom, o script usa o código ISO-3 GBR como fallback, evitando depender da variante de nome comum ou oficial retornada pela API. Por exemplo, Czech Republic pode ser associado a Czechia por meio de altSpellings. Países não encontrados não são descartados: permanecem na dimensão com CountryDataMatched = false e atributos ausentes. Linhas sem país continuam na tabela transacional, mas não são atribuídas artificialmente a uma região.

A contagem de correspondências, países não encontrados e linhas sem país é registrada em reports/country_enrichment_report.json. Na execução de validação de 30/11/2026, 35 dos 38 nomes de país foram associados; as três categorias não associadas foram Channel Islands, European Community e Unspecified. O relacionamento do Reino Unido (GBR) é verificado como regra essencial, pois concentra o mercado principal da base. O validador também verifica que o enriquecimento não alterou a quantidade de linhas, que cada país possui uma única linha na dimensão e que a correspondência é consistente entre fatos e dimensão.

### Limitação temporal

A resposta da API não fornece um ano de referência histórico para Population. Esse campo não deve ser interpretado como população em 2010–2011 nem utilizado como denominador histórico para inferir participação de mercado. Região, sub-região e capital são utilizadas somente como contexto geográfico.

## 3. Reprodutibilidade e validação

Execute scripts/prepare_data.py, depois scripts/enrich_countries.py e, por último, scripts/validar_dados.py --enriched. Os testes unitários são executados com python -m pytest -q. O GitHub Actions executa os testes e uma validação de pipeline que baixa a fonte UCI, consulta countries.dev e verifica os arquivos CSV resultantes.

Os CSVs gerados ficam em data/processed/ e são ignorados pelo Git para evitar versionar arquivos derivados e grandes.
