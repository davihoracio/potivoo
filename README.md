# PotiVoo — Previsão de Atraso de Voos em Natal

É possível prever se um voo partindo de Natal (SBSG) atrasará mais de 15 minutos usando companhia, destino, horário previsto, dia da semana e mês?

Classificação supervisionada com dados públicos da ANAC, entregue como um app em Streamlit apoiado por notebooks documentados.

## Definição do problema

| Item | Definição |
|---|---|
| Unidade de observação | Um voo regular com partida prevista de Natal |
| Variável-alvo | `atrasou = 1` se partida real − partida prevista > 15 min |
| Preditores | Companhia, destino, hora prevista, dia da semana, mês, feriado/véspera |
| Baseline | Prever sempre a classe mais comum ("não atrasa") |
| Modelos | Regressão logística e um modelo de árvores (Random Forest ou HistGradientBoosting) |
| Divisão | Temporal: treino nos meses mais antigos, teste nos últimos 3 meses |
| Métricas | F1, recall e PR-AUC da classe "atrasou", sempre comparados ao baseline |

**Regra contra vazamento:** nada que só se sabe depois do voo (partida real, chegada real, situação) entra como preditor.

## Dados

- Fonte: [VRA — Voo Regular Ativo (ANAC)](https://www.gov.br/anac/pt-br/assuntos/dados-e-estatisticas/historico-de-voos), CSVs mensais

Os CSVs brutos não ficam no Git. Baixe os arquivos mensais e salve em `data/raw/` sem editá-los.

**Fonte:** VRA — [Voo Regular Ativo (ANAC)](https://www.gov.br/anac/pt-br/assuntos/dados-e-estatisticas/historico-de-voos), CSVs mensais.

- **Período usado:** _(Letícia, issue 1)_
- **Data do download:** _(Letícia, issue 1)_

### Como baixar os dados

1. Acesse a página do VRA no link acima.
2. Baixe o CSV de cada mês do período indicado acima.
3. Salve todos os arquivos em `data/raw/` (crie a pasta se não existir), **sem editar nem renomear**.
4. Confira que há um arquivo por mês e que as colunas batem com o esperado pelo notebook 01.
Os CSVs brutos não ficam no Git.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# notebooks, na ordem
jupyter notebook notebooks/

# app
streamlit run app/app.py
```

## Estrutura

```
potivoo/
├── data/
│   ├── raw/          # CSVs originais da ANAC (fora do Git, nunca editar)
│   └── processed/    # base limpa gerada pelo notebook 01
├── notebooks/
│   ├── 01_preparacao.ipynb
│   ├── 02_exploracao.ipynb
│   └── 03_modelagem.ipynb
├── src/              # funções reutilizadas (limpeza, features)
├── models/           # modelo.joblib
├── app/app.py        # app Streamlit
├── figures/          # gráficos exportados
├── slides/           # apresentação
└── docs/PLANO.md     # cronograma e checklist
```

## Contribuições previstas para cada integrante: 
- **Letícia — P1 Dados:** coleta, limpeza, exploração e limitações dos dados.
- **Davi — P2 Modelagem:** divisão temporal, modelo de árvores, limiar, avaliação e análise de erros.
- **Luiz — P3 Produto:** README, features, dicionário, baseline e regressão logística, app, slides e entrega.

