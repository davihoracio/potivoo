# PotiVoo — Previsão de Atraso de Voos em Natal

É possível prever se um voo partindo de Natal (SBSG) atrasará mais de 15 minutos usando companhia, destino, horário previsto e dia da semana?

**Trilha B (predição):** classificação supervisionada com dados públicos da ANAC, entregue como um app em Streamlit apoiado por notebooks documentados.

**App publicado:** [potivoo.streamlit.app](https://potivoo.streamlit.app/)

## Definição do problema

| Item | Definição |
|---|---|
| Unidade de observação | Um voo regular com partida prevista de Natal |
| Variável-alvo | `atrasou = 1` se partida real − partida prevista > 15 min |
| Preditores | Companhia, destino, hora prevista, dia da semana, feriado/véspera |
| Baseline | Prever sempre a classe mais comum ("não atrasa") |
| Modelos | Regressão logística e HistGradientBoosting com `class_weight="balanced"` (modelo final) |
| Divisão | Temporal: treino nos meses mais antigos, teste nos últimos 3 meses |
| Validação | `TimeSeriesSplit` (5 dobras) só no treino, para escolher o modelo, os hiperparâmetros e o limiar |
| Métricas | F1, recall e PR-AUC da classe "atrasou", sempre comparados ao baseline |

**Regra contra vazamento:** nada que só se sabe depois do voo (partida real, chegada real, situação) entra como preditor.

## Principais resultados

As métricas do teste (agosto a outubro de 2026, 2.284 voos, 14,0% atrasados) foram calculadas uma única vez, com o limiar de 0,54 escolhido antes no treino.

| Métrica (classe "atrasou") | Baseline | Modelo final |
|---|---|---|
| F1 | 0,000 | 0,357 |
| Recall | 0,000 | 0,542 |
| Precisão | 0,000 | 0,267 |
| PR-AUC | 0,140 | 0,263 |

- O modelo encontra 173 dos 319 atrasos do teste, ao custo de 476 alarmes falsos.
- O PR-AUC é quase o dobro do baseline, mas o sinal é fraco: companhia, destino e horário explicam só parte do atraso. O resto depende de fatores que não estão na base, como clima e tráfego.
- A pontuação do modelo não é uma probabilidade calibrada: o peso `balanced` a infla (média de 0,45 contra uma taxa real de 0,14). Por isso o notebook 03 calcula a taxa real de atraso de cada faixa de pontuação, salva em `models/metricas.json`, que é o número a mostrar para o usuário.
- Os erros se concentram em alguns casos: os voos da manhã quase nunca são marcados, e o modelo deixa passar 87% dos atrasos nessa faixa. Os detalhes estão no notebook 03.

## Limitações

- Cobre só voos regulares (VRA), sem fretados nem aviação geral, e só partidas de Natal: o resultado não se generaliza para outros aeroportos.
- Não há dados de clima nem de tráfego aéreo, as principais causas de atraso que ficam de fora.
- A malha das companhias muda com o tempo; rotas novas ou raras têm poucos exemplos no treino.
- O teste cobre só 3 meses e pode não representar a sazonalidade do ano inteiro.

Versão detalhada, com os números da análise de erros, em `docs/limitacoes.md`.

## Dificuldades

Os dados deram mais trabalho que o modelo. O script de download montava errado o nome de alguns CSVs, porque a ANAC não põe zero à esquerda no mês, e baixar os 24 meses direto do site é lento; por isso o `src.download` passou a usar o nome da ANAC e a baixar, por padrão, uma cópia dos arquivos publicada numa release, conferida por checksum. Na preparação, a leitura das datas precisou ser corrigida e a base recalculada, e a exploração revelou um voo (MSI 6549) com partida 4.260 minutos antes da prevista, uma inconsistência de data que nos fez voltar ao notebook 01 para tirá-lo do alvo. Na modelagem, o `HistGradientBoostingClassifier` separa por padrão 10% do treino ao acaso para decidir quando parar, sem respeitar a ordem do tempo; só percebemos isso depois da primeira análise de erros, desligamos o `early_stopping` e refizemos a análise. O peso `balanced` infla a pontuação (média de 0,45 para uma taxa real de 0,14), então o app mostra a taxa real de atraso de cada faixa em vez da pontuação. Por fim, o mês ficou fora dos preditores, porque agosto a outubro só têm um ano de histórico no treino, e o README passou a exigir Python 3.12, porque o `numpy` fixado no `requirements.txt` não instala no 3.11.

## Dados

- **Fonte:** VRA — [Voo Regular Ativo (ANAC)](https://www.gov.br/anac/pt-br/assuntos/dados-e-estatisticas/historico-de-voos), CSVs mensais
- **Período usado:** novembro/2024 a outubro/2026 (24 meses)
- **Data do download:** 02/12/2026
- **Integridade:** o SHA-256 de cada arquivo está em `data/checksums.sha256`

Os CSVs brutos não ficam no Git. O `src.download` baixa uma cópia idêntica dos 24 arquivos, publicada numa release deste repositório, e confere os checksums.

### Condições de uso, privacidade e representatividade

- **Uso:** o VRA é publicado pela ANAC no seu portal de dados abertos. Pela Política de Dados Abertos do Poder Executivo federal (Decreto nº 8.777/2016), dados abertos são disponibilizados sob licença aberta, que permite usar, cruzar e redistribuir os dados desde que se credite a fonte. A cópia na release deste repositório mantém os arquivos sem alteração e cita a ANAC como fonte.
- **Privacidade:** a base não tem dados pessoais. Cada linha é um voo, com companhia, número do voo, aeroportos e horários; não há passageiros nem tripulantes.
- **Representatividade:** a base cobre só voos regulares, e o projeto usa só as partidas de Natal. Voos cancelados e voos sem horário previsto ou real ficam fora do alvo; o notebook 01 documenta quantos são e por quê.

O dicionário de variáveis está em `docs/dicionario_variaveis.md`.

## Como rodar

Requer Python 3.12 ou mais novo, porque o `numpy` fixado no `requirements.txt` não instala no 3.11 (o projeto foi desenvolvido com o 3.13).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1. dados: baixa os 24 CSVs para data/raw/ e confere os checksums
python -m src.download
# alternativa, direto do site da ANAC (mais lento): python -m src.download --anac

# 2. notebooks, nesta ordem: 01 (gera data/processed/), 02 e 03 (gera models/ e figures/03_*)
jupyter notebook notebooks/

# 3. testes
python -m pytest

# 4. app
streamlit run app/app.py
```

O notebook 03 regrava `models/modelo.joblib` e `models/metricas.json`. O modelo salvo depende da versão do scikit-learn: use as versões do `requirements.txt`.

## Estrutura

```
potivoo/
├── data/
│   ├── raw/              # CSVs originais da ANAC (fora do Git, nunca editar)
│   ├── processed/        # base limpa gerada pelo notebook 01 (fora do Git)
│   └── checksums.sha256  # SHA-256 dos CSVs brutos
├── notebooks/
│   ├── 01_preparacao.ipynb
│   ├── 02_exploracao.ipynb
│   └── 03_modelagem.ipynb
├── src/                  # download, validação, divisão temporal, features e estilo dos gráficos
├── tests/                # testes do src/
├── models/               # modelo.joblib e metricas.json
├── app/app.py            # app Streamlit
├── figures/              # gráficos exportados
├── slides/               # apresentação
└── docs/
    ├── PLANO.md                 # cronograma e checklist
    ├── dicionario_variaveis.md
    └── limitacoes.md
```

## Equipe e divisão de tarefas

| Integrante | Matrícula | Papel | Responsável por |
|---|---|---|---|
| Anna Letícia Fernandes Barbosa | 20240018947 | Dados | Download e validação dos dados, limpeza e preparação (notebook 01), exploração (notebook 02), revisão de vazamento, limitações, consolidação dos notebooks, slides de dados e exploração |
| Davi Horácio de Souza | 20250059934 | Modelagem | Divisão temporal, script de download (`src/download.py`), modelo de árvores com validação temporal, desbalanceamento e limiar, avaliação no teste, modelo salvo e `metricas.json`, análise de erros e conclusão (notebook 03), consolidação dos notebooks, slides de método e resultados |
| Luiz Henrique Freire de França | 20250032190 | Produto | README, features, dicionário de variáveis, estilo dos gráficos, baseline e regressão logística, app e publicação, template, estrutura, abertura e conclusão dos slides, revisão final e entrega |

As tarefas de cada pessoa estão nas [issues](https://github.com/davihoracio/potivoo/issues). Todos revisam o trabalho dos outros e devem conseguir explicar o projeto inteiro.
