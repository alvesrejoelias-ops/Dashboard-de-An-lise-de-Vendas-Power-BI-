# Roteiro de construção do dashboard

## Modelo

- Tabela fato: `Vendas`, uma linha por pedido simplificado.
- Dimensão calendário: `Calendario`, criada com DAX.
- Relacionamento: `Calendario[Date]` 1:* `Vendas[OrderDate]`, filtro em uma direção.
- Não crie relacionamento entre atributos que já estão na própria tabela Vendas.

## Página 1 — Visão geral

**Objetivo:** responder rapidamente como estão as vendas.

- Cartões: Receita Líquida, Lucro, Margem de Lucro, Pedidos e Unidades Vendidas.
- Linha: Receita Líquida por mês (eixo Calendario[AnoMes]).
- Barras: Receita Líquida por Categoria.
- Barras ou mapa: Receita Líquida por Região/Estado.
- Segmentadores: Ano, Região e Canal.

## Página 2 — Produtos e canais

**Objetivo:** identificar o que vende e por onde vende.

- Matriz: Categoria > Produto com Receita Líquida, Lucro, Margem e Unidades.
- Barras: Receita Líquida por Canal.
- Barras: Unidades Vendidas por Produto.
- Segmentadores: Categoria e Canal.

## Página 3 — Rentabilidade

**Objetivo:** avaliar descontos e rentabilidade.

- Dispersão: Receita Líquida × Margem por Produto.
- Tabela: Produto, Receita Bruta, Desconto Concedido, Receita Líquida, Custo Total e Lucro.
- Cartões: Desconto Médio e Margem de Lucro.
- Use formatação condicional para destacar margens menores.

## Padrões visuais

- Formate valores como moeda (R$) e percentuais como %.
- Use títulos que expressem a pergunta respondida pelo gráfico.
- Mantenha os mesmos filtros e convenções nas páginas.
- Evite excesso de gráficos; priorize leitura e comparação.
- Adicione texto discreto informando: "Base sintética para fins educacionais".

## Checklist antes de publicar o PBIX

- [ ] Conferir tipos de dados e ausência de nulos.
- [ ] Marcar Calendario como tabela de datas.
- [ ] Conferir relacionamento 1:* e direção de filtro.
- [ ] Validar manualmente Receita Líquida, Lucro e Margem.
- [ ] Testar todos os segmentadores e interações.
- [ ] Conferir títulos, unidades, moeda e percentuais.
- [ ] Adicionar captura de tela ao README.
- [ ] Salvar o arquivo PBIX somente após revisão.
