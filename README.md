# Dashboard de Análise de Vendas — Power BI

Projeto de portfólio para demonstrar preparação, modelagem, análise e comunicação de indicadores comerciais com Power BI e DAX.

## Situação do projeto

Este repositório contém a base CSV, documentação, medidas DAX, roteiro de construção, tema visual e um validador em Python. O arquivo binário do relatório (.pbix) ainda precisa ser montado no Power BI Desktop seguindo o roteiro abaixo; não vou apresentar um PBIX inexistente como concluído.

## Dados

- Arquivo: `data/vendas.csv`
- 60 registros de vendas, com datas de 2025.
- **Atenção:** a base é sintética e foi criada exclusivamente para fins didáticos. Não representa uma empresa, clientes ou transações reais.
- A base permite analisar receita líquida, custo, lucro, margem, volume, categorias, regiões e canais.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `data/vendas.csv` | Base de vendas para importar no Power BI |
| `dax/medidas.dax` | Medidas DAX e tabela calendário |
| `powerquery/transformacao.m` | Exemplo de transformação e tipagem |
| `powerbi/tema.json` | Tema visual importável no Power BI |
| `docs/dicionario-de-dados.md` | Definição dos campos e regras de negócio |
| `docs/roteiro-dashboard.md` | Modelo de dados, páginas e visuais recomendados |
| `scripts/validar_dados.py` | Verificações automáticas da base |

## Como executar

1. Baixe ou clone este repositório.
2. Abra o Power BI Desktop e selecione **Obter dados > Texto/CSV**.
3. Importe `data/vendas.csv` e carregue a tabela com o nome `Vendas`.
4. Confira os tipos de dados conforme `docs/dicionario-de-dados.md`.
5. Crie a tabela calendário e as medidas usando `dax/medidas.dax`.
6. Configure o relacionamento indicado no roteiro.
7. Importe `powerbi/tema.json` em **Exibir > Temas > Procurar temas**.
8. Construa as páginas seguindo `docs/roteiro-dashboard.md`.

## Validação local

Requer Python 3.10 ou superior. O validador usa apenas a biblioteca padrão:

```bash
python scripts/validar_dados.py
```

## Indicadores principais

- Receita líquida: quantidade × preço unitário × (1 − desconto).
- Custo total: quantidade × custo unitário.
- Lucro: receita líquida − custo total.
- Margem: lucro ÷ receita líquida.
- Ticket médio: receita líquida ÷ número de pedidos.

Neste conjunto didático, cada linha representa um pedido simplificado com um único produto. Por isso, a contagem de linhas é usada como quantidade de pedidos.

## Próximas etapas

- Montar o relatório visual no Power BI Desktop e adicionar capturas de tela.
- Revisar a experiência de navegação, filtros e acessibilidade.
- Validar os resultados das medidas no próprio Power BI.
- Publicar o arquivo `.pbix` apenas quando estiver construído e revisado.

## Licença e uso

Material educacional. A base é sintética; pode ser reutilizada e adaptada para estudo, desde que sua natureza fictícia seja preservada.
