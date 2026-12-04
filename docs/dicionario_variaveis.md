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



## Colunas da base processada
 
| Nome | Tipo | Unidade | Descrição | Origem | Entra no modelo? |
|---|---|---|---|---|---|
| *empresa_aerea* | texto (ICAO) | código ICAO | Companhia aérea responsável pelo voo (ex.: GLO, MSI) | bruta | Sim: conhecida antes do voo |
| *numero_voo* | texto | - | Número comercial do voo | bruta | Não: identificador com muitos valores distintos |
| *codigo_autorizacao_di* | texto | - | Código de autorização/DI do voo | bruta | Não: identificador, traz pouca informação |
| *tipo_linha* | texto | - | Código do tipo de linha aérea (nacional/internacional) | bruta | Não nesta etapa: conhecida antes do voo, mas ainda não avaliada |
| *aerodromo_origem* | texto (ICAO) | código ICAO | Aeroporto de origem | bruta | Não: constante (sempre SBSG nesta base) |
| *aerodromo_destino* | texto (ICAO) | código ICAO | Aeroporto de destino | bruta | Sim: conhecida antes do voo |
| *partida_prevista* | datetime | data e hora (local) | Horário programado de partida | bruta | Sim, via features temporais: é decomposta em *hora*, *dia_semana*, *mes*, *feriado* e *vespera_feriado* |
| *chegada_prevista* | datetime | data e hora (local) | Horário programado de chegada | bruta | Não nesta etapa: conhecida antes do voo, mas ainda não usada |
| *partida_real* | datetime | data e hora (local) | Horário em que o voo efetivamente partiu; ausente em cancelados | bruta | **Não: vazamento.** Só é conhecida após a decolagem; serve apenas para construir o alvo |
| *chegada_real* | datetime | data e hora (local) | Horário em que o voo efetivamente chegou; ausente em cancelados | bruta | **Não: vazamento.** Só é conhecida após o pouso |
| *situacao_voo* | categórica | - | REALIZADO ou CANCELADO | bruta | **Não: vazamento.** É o desfecho do voo |
| *codigo_justificativa* | numérica | - | Código de justificativa de atraso ou cancelamento | bruta | **Não: vazamento.** É registrada depois do ocorrido (e é quase 100% nula nesta base) |



## Features Criadas em src/features.py
| Nome | Tipo | Unidade | Descrição | Origem | Entra no modelo? |
|---|---|---|---|---|---|
| *hora* | int | hora (0 a 23) | Hora prevista de partida | derivada | Sim, é conhecida antes do voo, captura horários de pico |
| *dia_semana* | int | 0 = segunda, 6 = domingo | Dia da semana da partida prevista | derivada | Sim, é conhecida antes do voo, captura padrão semanal |
| *mes* | int | mês (1 a 12) | Mês da partida prevista | derivada | Sim, captura informações de sazonalidade |
| *feriado* | int (0/1) | binária | 1 se a data é feriado nacional ou estadual do RN, incluindo Carnaval e Corpus Christi | derivada | Sim, feriados concentram demanda e podem aumentar atrasos |
| *vespera_feriado* | int (0/1) | binária | 1 se o dia seguinte é feriado | derivada | Sim, pois antecede picos de viagem |