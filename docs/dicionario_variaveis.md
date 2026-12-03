# Dicionário de variáveis

Este documento descreve as colunas do dataset processado e as features criadas em `src/features.py`

**Legenda**
 
- **Origem**: bruta: veio da fonte de dados ou derivada: criada pela pipeline.
- **Entra no modelo?**: Sim, Não ou A decidir (junto do motivo).
- Colunas marcadas como **Não: vazamento** só existem depois que o voo acontece e **não podem ser usadas como preditoras**.



## Features vindas do conjunto de dados 
| Nome | Tipo | Unidade | Descrição | Origem | Entra no modelo? |
|---|---|---|---|---|---|
| *ICAO Empresa Aérea* | texto | código ICAO | Companhia aérea responsável pelo voo | bruta | Sim, é conhecida antes do voo |
| *Número Voo* | int | - | Número do voo | bruta | Ainda não decidido: conhecida antes do voo, mas tem muitos valores distintos |
| *Código Autorização (DI)* | texto | - | Código de autorização do voo | bruta | A decidir: na amostra é sempre 0, traz pouca informação |
| *Código Tipo Linha* | texto | - | Tipo da linha aérea | bruta | A decidir: conhecida antes do voo, verificar se varia |
| *ICAO Aeródromo Origem* | texto | código ICAO | Aeroporto de origem | bruta | Sim, é conhecida antes do voo |
| *ICAO Aeródromo Destino* | texto | código ICAO | Aeroporto de destino | bruta | Sim, é conhecida antes do voo |
| *Partida Prevista* | datetime | data e hora | Horário previsto de partida | bruta | Sim: conhecida antes do voo; base das features temporais (ela própria é decomposta em *hora*, *dia_semana* e *mes*) |
| *Chegada Prevista* | datetime | data e hora | Horário previsto de chegada | bruta | Sim: conhecida antes do voo |
| *Partida Real* | datetime | data e hora | Horário em que o voo efetivamente partiu | bruta | **Não: vazamento.** Só é conhecida após a decolagem |
| *Chegada Real* | datetime | data e hora | Horário em que o voo efetivamente chegou | bruta | **Não: vazamento.** Só é conhecida após o pouso |
| *Situação Voo* | texto | - | Resultado do voo (ex.: REALIZADO) | bruta | **Não: vazamento.** É o desfecho do voo |
| *Código Justificativa* | texto | - | Motivo registrado para atraso ou cancelamento | bruta | **Não: vazamento.** É registrada depois do ocorrido |

## Features Criadas em src/features.py
| Nome | Tipo | Unidade | Descrição | Origem | Entra no modelo? |
|---|---|---|---|---|---|
| *hora* | int | hora (0 a 23) | Hora prevista de partida | derivada | Sim, é conhecida antes do voo, captura horários de pico |
| *dia_semana* | int | 0 = segunda, 6 = domingo | Dia da semana da partida prevista | derivada | Sim, é conhecida antes do voo, captura padrão semanal |
| *mes* | int | mês (1 a 12) | Mês da partida prevista | derivada | Sim, captura informações de sazonalidade |
| *feriado* | int (0/1) | binária | 1 se a data é feriado nacional ou estadual do RN, incluindo Carnaval e Corpus Christi | derivada | Sim, feriados concentram demanda e podem aumentar atrasos |
| *vespera_feriado* | int (0/1) | binária | 1 se o dia seguinte é feriado | derivada | Sim, pois antecede picos de viagem |