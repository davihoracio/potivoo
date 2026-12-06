# Limitações

Este documento reúne as limitações do projeto PotiVoo. Cada ponto vem com o que foi observado nos notebooks 01 a 03.

## Escopo dos dados

- A base cobre só voos regulares (VRA), partindo de Natal (SBSG). Fretados, táxi aéreo e aviação geral não entram no VRA e não são cobertos pelo projeto.
- `aerodromo_origem` é constante (sempre SBSG): o resultado vale para partidas de Natal, não para chegadas nem para outros aeroportos (ver "Generalização", abaixo).
- Voos cancelados (sem `partida_real`) e os 202 voos sem `partida_prevista` ficam fora do alvo, porque não têm como ser classificados em atrasou/não atrasou nem posicionados na divisão temporal (notebook 01 e notebook 02). Isso não é uma falha do modelo, mas limita o que a base representa: a taxa de atraso é calculada só sobre os voos com desfecho conhecido.

## Sem dados de clima e de tráfego aéreo

- A base não traz clima (chuva, vento, visibilidade), tráfego aéreo, restrições de espaço aéreo, nem o estado operacional da companhia (ex.: aeronave atrasada do voo anterior, problema de manutenção).
- A análise de erros do notebook 03 mostra o efeito disso: companhia, destino, horário e calendário explicam parte do padrão, mas dois voos com a mesma companhia, destino e horário recebem a mesma pontuação, mesmo que um atrase e o outro não. No teste, o modelo final ainda deixa passar 46% dos atrasos (recall de 0,542) com precisão de 0,267.
- Isso é coerente com a importância por permutação (notebook 03, `figures/03_importancia_variaveis.png`): destino (queda de 0,092 no PR-AUC) e hora prevista (0,064) concentram quase todo o sinal; companhia, dia da semana e feriado têm efeito menor que a variação entre repetições.

## Mudanças de malha das companhias ao longo do tempo

- A malha aérea (quais companhias voam para quais destinos, com que frequência) muda com o tempo, e o treino usa só a malha observada entre nov/2024 e jul/2026. Rotas novas, descontinuadas ou muito raras no período de treino têm poucos exemplos, e o modelo tende a errar mais nelas.
- No notebook 02, 4 destinos com menos de 30 voos no treino ficaram de fora do gráfico de taxa de atraso por destino, por não terem volume suficiente para uma taxa confiável.
- No notebook 03, companhias com poucos voos no teste (ex.: JES, com só 4 atrasos) não dão base para conclusão, e o app avisa quando a companhia ou a rota tem menos de 30 voos no treino.
- O app usa as rotas vistas no treino (`metricas["rotas"]`) para não oferecer combinações companhia/destino que nunca existiram na base, mas isso também significa que uma rota nova, criada depois do período de treino, não é reconhecida pelo formulário.

## Teste curto (3 meses) e possível sazonalidade

- O teste cobre só agosto a outubro de 2026 (2.284 voos). É um recorte curto para capturar toda a sazonalidade do ano: dezembro (16,7%) e abril (16,3%) têm as taxas de atraso mais altas no treino, e julho (11,3%) e março (11,9%), as mais baixas (notebook 02) — nenhum desses meses está no teste.
- Por isso o mês não entra como preditor (notebook 03): agosto, setembro e outubro só aparecem no treino em 2025 (um único ano), e nas primeiras dobras do `TimeSeriesSplit` o modelo teria poucos meses de histórico para aprender com eles.
- A análise de erros mostra que a taxa de falso negativo fica estável entre agosto e outubro (entre 42% e 51%, `figures/03_erros_por_mes.png`), mas isso só garante estabilidade dentro da janela testada — não diz como o modelo se sairia em dezembro ou em outro período de pico, que o teste não cobre.

## Generalização para outros aeroportos

- O modelo foi treinado e avaliado só com partidas de Natal. Outro aeroporto tem outra malha de companhias e destinos, outro perfil de horários de pico e outra exposição a clima e tráfego, então os preditores, o limiar (0,54) e as faixas de risco não se transferem diretamente para outro aeroporto sem retreinar com dados próprios.
- Mesmo dentro de Natal, o modelo aprendeu o histórico de atraso por destino e horário, não uma causa física do atraso — o que limita a extrapolação até para destinos ou faixas de horário com pouco histórico na própria base (ver "mudanças de malha", acima).

## O que a análise de erros mostra

- **Destino e horário concentram o sinal; companhia, dia da semana e feriado quase não contribuem sozinhos** (`figures/03_importancia_variaveis.png`). O efeito da companhia aparece em boa parte embutido no destino: 48% dos voos da TAM vão para SBGR e 67% dos da TAP vão para LPPT, dois destinos com taxa de atraso acima da média.
- **Os alertas do modelo se concentram em poucos destinos** (`figures/03_erros_por_destino.png`): para SBGR e SBKP, o modelo marca a maioria dos voos como atraso (falso positivo de 58% e 65%), mas também pega quase todos os atrasos reais desses destinos. Para SBSP, SBSV e SBCF, o modelo nunca marca atraso, e todo atraso real nesses destinos passa despercebido.
- **De madrugada e de manhã, o modelo quase não detecta atraso** (`figures/03_erros_por_faixa_horaria.png`): falso negativo de 89% e 87%, respectivamente. São faixas com poucos atrasos no total (28 e 39 no teste) e baixa taxa de atraso de base, então o modelo aprendeu a quase nunca marcar essas faixas como risco.
- **Os erros não pioram ao longo do teste** (`figures/03_erros_por_mes.png`): falso negativo entre 42% e 51% de agosto a outubro, sem tendência de queda de desempenho dentro do período avaliado.
- Em conjunto, isso quer dizer que o modelo aponta risco relativo com base em padrão histórico de destino e horário, não causa individual de atraso — e erra de formas diferentes dependendo de para onde e a que horas o voo parte. Essa leitura deve acompanhar qualquer número de desempenho mostrado no app ou nos slides.
