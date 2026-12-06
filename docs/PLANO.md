# Plano e checklist (30/11 a 07/12)

A análise fica pronta até quinta (03/12); o app e os slides vêm depois, nunca antes. Marquem cada tarefa ao concluir.

## Dia 1 — Seg 30/11: proposta e dados

- [ ] Todos: reunião de 30 min para fechar pergunta, alvo (>15 min) e divisão de papéis
- [x] P2: montar a proposta de 2 slides (problema e dados / plano de execução) e enviar ao professor
- [x] P1: baixar os CSVs mensais do VRA (2 anos) e confirmar que têm partida prevista e real
- [x] P3: criar o repositório no GitHub com a estrutura de pastas, `.gitignore` e `requirements.txt`

## Dia 2 — Ter 01/12: preparação

- [x] P1: juntar os meses, filtrar partidas de SBSG, padronizar nomes de colunas, datas e fuso
- [x] P1: tratar cancelados (separar e excluir do alvo, documentando), duplicados e horários ausentes
- [x] P1: criar o alvo `atrasou` e o dicionário de variáveis (nome, tipo, unidade, descrição)
- [x] P2: escrever a função de divisão temporal treino/teste e separar o teste ANTES da exploração
- [x] P3: rascunhar o README (integrantes, pergunta, fonte e versão dos dados, como rodar)

## Dia 3 — Qua 02/12: exploração (só no treino)

- [x] P1: taxa de atraso geral, por companhia, hora do dia, dia da semana, mês e destino
- [x] P1: distribuição dos minutos de atraso e investigação dos extremos (erro ou atraso real?)
- [x] P2: baseline (classe majoritária) e primeira regressão logística com pipeline (`ColumnTransformer` + `OneHotEncoder`)
- [x] P3: padronizar o estilo dos gráficos (títulos, rótulos, unidades) e salvar os melhores em `figures/`
- [x] Todos: acompanhamento de fim de semana 1 — checar a lista do slide 21 do professor

## Dia 4 — Qui 03/12: modelagem

- [x] P2: modelo de árvores (Random Forest ou HistGradientBoosting) com validação cruzada temporal (`TimeSeriesSplit`) e ajuste modesto de hiperparâmetros
- [x] P2: tratar o desbalanceamento (`class_weight`) e escolher o limiar de decisão no treino
- [x] P2: avaliar UMA vez no teste: F1, recall, PR-AUC e matriz de confusão, lado a lado com o baseline
- [x] P2: salvar o pipeline final em `models/modelo.joblib`
- [ ] P1: revisar o notebook de modelagem procurando vazamento
- [ ] P3: começar o app: layout, carregar o modelo, formulário (companhia, destino, data, hora)

## Dia 5 — Sex 04/12: erros e app

- [x] P2: análise de erros: onde o modelo erra mais (companhia, faixa de horário, mês) e importância das variáveis
- [x] P1: escrever as limitações (só voos regulares, sem clima, mudanças de malha, generalização para outros aeroportos)
- [ ] P3: app com 3 páginas: "Vai atrasar?" (previsão + probabilidade), "Panorama" (gráficos da exploração), "Sobre o modelo" (métricas vs baseline e limitações)

## Dia 6 — Sáb 05/12: documentação e slides

- [ ] P1 + P2: consolidar o notebook na ordem exigida: problema, dados, preparação, exploração, método, resultados, limitações, conclusão, contribuições
- [ ] P3: slides finais (problema, dados, decisões, resultados, limitações, resposta) para 10 min
- [ ] P3: publicar o app no Streamlit Community Cloud (link para a mostra)

## Dia 7 — Dom 06/12: teste e ensaio

- [ ] Todos: clonar o repositório numa máquina limpa e rodar tudo do zero seguindo o README
- [ ] Todos: ensaio cronometrado da apresentação + demo de 1 min do app
- [ ] Todos: cada pessoa explica em voz alta uma parte que NÃO fez

## Dia 8 — Seg 07/12: entrega

- [ ] P3: revisão final do checklist abaixo e entrega no canal definido pelo professor

## Checklist de qualidade antes da entrega

- [x] O teste foi separado antes da exploração e usado uma única vez
- [x] Nenhum preditor depende de algo que só se sabe depois do voo
- [x] Transformações (encoding, escalonamento) ajustadas só no treino, dentro de um `Pipeline`
- [x] Todos os modelos comparados com o baseline nas mesmas métricas
- [x] Análise de erros feita e comentada
- [ ] O notebook roda do início ao fim sem erros numa máquina limpa
- [ ] Figuras com rótulos e unidades, legíveis no projetor
- [x] Limitações e fontes documentadas; contribuições de cada pessoa no README
- [ ] Apresentação cabe em 10 min e todos falam
- [ ] Cada integrante consegue explicar a pergunta, os dados, o método e as conclusões

Um modelo que não supera o baseline ainda pode ser um excelente projeto, se a investigação for bem feita e bem interpretada.

## Riscos e plano B

| Risco | Sinal | Plano B |
|---|---|---|
| Download do VRA falha ou formato mudou | Até o fim de 30/11 sem dados abertos no pandas | Trocar para a ideia 2 (acidentes PRF no RN), mantendo a mesma estrutura de Trilha B |
| Poucos voos de Natal (base pequena) | Menos de ~10 mil voos no período | Ampliar para todas as capitais do Nordeste e usar o aeroporto de origem como preditor |
| Modelo não supera o baseline | PR-AUC igual à proporção de atrasos | Manter o resultado e explicar por quê (falta de clima, tráfego) na análise de erros |
| App atrasa | App não está rodando na sexta à noite | Entregar só a página "Vai atrasar?" e mostrar o notebook na apresentação |
| Proposta não aprovada a tempo | Sem retorno até 01/12 | Seguir com a preparação, que vale para qualquer ajuste de escopo |
