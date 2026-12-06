# Dicionário de variáveis

Este documento descreve as colunas do dataset processado e as features criadas em `src/features.py`

**Legenda**
 
- **Origem**: bruta: veio da fonte de dados ou derivada: criada pela pipeline.
- **Entra no modelo?**: Sim, Não ou A decidir (junto do motivo).
- Colunas marcadas como **Não: vazamento** só existem depois que o voo acontece e **não podem ser usadas como preditoras**.



## Colunas da base processada
 
| Nome | Nome na fonte | Tipo | Unidade | Descrição | Origem | Entra no modelo? |
|---|---|---|---|---|---|---|
| *empresa_aerea* | ICAO Empresa Aérea | texto (ICAO) | código ICAO | Companhia aérea responsável pelo voo (ex.: GLO, MSI) | bruta | Sim: conhecida antes do voo |
| *numero_voo* | Número Voo | texto | - | Número comercial do voo | bruta | Não: identificador com muitos valores distintos |
| *codigo_autorizacao_di* | Código Autorização (DI) | texto | - | Código de autorização/DI do voo | bruta | Não: identificador, traz pouca informação |
| *tipo_linha* | Código Tipo Linha | texto | - | Código do tipo de linha aérea (nacional/internacional) | bruta | Não nesta etapa: conhecida antes do voo, mas ainda não avaliada |
| *aerodromo_origem* | ICAO Aeródromo Origem | texto (ICAO) | código ICAO | Aeroporto de origem | bruta | Não: constante (sempre SBSG nesta base) |
| *aerodromo_destino* | ICAO Aeródromo Destino | texto (ICAO) | código ICAO | Aeroporto de destino | bruta | Sim: conhecida antes do voo |
| *partida_prevista* | Partida Prevista | datetime | data e hora (local) | Horário programado de partida | bruta | Sim, via features temporais: é decomposta em *hora*, *dia_semana*, *feriado* e *vespera_feriado* |
| *chegada_prevista* | Chegada Prevista | datetime | data e hora (local) | Horário programado de chegada | bruta | Não: conhecida antes do voo, mas não avaliada nesta etapa |
| *partida_real* | Partida Real | datetime | data e hora (local) | Horário em que o voo efetivamente partiu; ausente em cancelados | bruta | **Não: vazamento.** Só é conhecida após a decolagem; serve apenas para construir o alvo |
| *chegada_real* | Chegada Real | datetime | data e hora (local) | Horário em que o voo efetivamente chegou; ausente em cancelados | bruta | **Não: vazamento.** Só é conhecida após o pouso |
| *situacao_voo* | Situação Voo | categórica | - | REALIZADO ou CANCELADO | bruta | **Não: vazamento.** É o desfecho do voo |
| *codigo_justificativa* | Código Justificativa | numérica | - | Código de justificativa de atraso ou cancelamento | bruta | **Não: vazamento.** É registrada depois do ocorrido (e é 100% nula nesta base) |
| *atraso_minutos* | - | numérica | minutos | partida_real − partida_prevista; ausente quando não há alvo | derivada | **Não: vazamento.** Usa a partida real; serve só para construir o alvo |
| *atrasou* | - | binária (0/1, ausente sem alvo) | - | 1 se atraso_minutos > 15, 0 caso contrário | derivada | É a variável-alvo |
| *motivo_alvo_ausente* | - | categórica | - | Por que o alvo não pôde ser calculado: cancelado, sem horario previsto ou real, inconsistencia de data; vazio quando o alvo existe | derivada | Não: auxiliar, documenta as linhas sem alvo |



## Features Criadas em src/features.py
| Nome | Tipo | Unidade | Descrição | Origem | Entra no modelo? |
|---|---|---|---|---|---|
| *hora* | int | hora (0 a 23) | Hora prevista de partida | derivada | Sim, é conhecida antes do voo, captura horários de pico |
| *dia_semana* | int | 0 = segunda, 6 = domingo | Dia da semana da partida prevista | derivada | Sim, é conhecida antes do voo, captura padrão semanal |
| *mes* | int | mês (1 a 12) | Mês da partida prevista | derivada | Não: usado só na análise de erros (o motivo está no notebook 03) |
| *feriado* | int (0/1) | binária | 1 se a data é feriado nacional ou estadual do RN, incluindo Carnaval e Corpus Christi | derivada | Sim, feriados concentram demanda e podem aumentar atrasos |
| *vespera_feriado* | int (0/1) | binária | 1 se o dia seguinte é feriado | derivada | Sim, pois antecede picos de viagem |