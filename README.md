# Centro Inteligente de Monitoramento de Ativos Rodoviários (CMA)

**Challenge Motiva 2026 | Sprint 1 | Ciência da Computação - FIAP | Tribo Solarian**

Este documento reúne a pesquisa, a análise e a proposta para o Centro Inteligente de Monitoramento de Ativos Rodoviários (CMA). A Sprint 1 é dedicada à compreensão do problema, à organização dos dados e à definição da arquitetura, dos indicadores e dos critérios de decisão que orientarão o desenvolvimento.

## Sumário

1. [Equipe](#1-equipe)
2. [Problema e contexto do desafio](#2-problema-e-contexto-do-desafio)
3. [Resultados das três frentes de pesquisa](#3-resultados-das-três-frentes-de-pesquisa)
4. [Dados e indicadores de condição](#4-dados-e-indicadores-de-condição)
5. [Arquitetura do CMA](#5-arquitetura-do-cma)
6. [Regras de diagnóstico, classificação e priorização](#6-regras-de-diagnóstico-classificação-e-priorização)
7. [Painel operacional](#7-painel-operacional)
8. [Papel da análise computacional e da Inteligência Artificial](#8-papel-da-análise-computacional-e-da-inteligência-artificial)
9. [Plano para a Sprint 2](#9-plano-para-a-sprint-2)
10. [Critérios adotados e limitações](#10-critérios-adotados-e-limitações)
11. [Referências](#11-referências)

## 1. Equipe

| Integrante | RM |
|---|---|
| Cláudio Roberto Grillo Reis Silveira | RM575353 |
| Vitor Lima Montiel | RM575458 |
| Wallace Gabriel Américo Albuquerque | RM575435 |
| Victor Augusto dos Santos Souza | RM576021 |
| Thales Martins Oliveira Barros | RM574664 |

## 2. Problema e contexto do desafio

A Motiva, nome adotado pela antiga CCR em abril de 2025 [1], administra 4.698 km de rodovias em 7 estados brasileiros, por meio de 12 concessionárias, e mantém 3.356 câmeras de monitoramento [2]. A operação dessas rodovias depende de equipamentos tecnológicos instalados ao longo da pista: câmeras de circuito fechado de televisão (CFTV), painéis de mensagens variáveis (PMV), sistemas de análise de tráfego (SAT), estações meteorológicas (SCA) e telefones de emergência (Callbox).

Esses equipamentos geram continuamente leituras, alarmes e registros de manutenção. O problema apresentado no desafio é que essas informações ficam distribuídas em sistemas e planilhas diferentes, o que dificulta identificar quais equipamentos precisam de atenção e em que ordem devem ser atendidos. A quantidade de alarmes, isoladamente, não responde a essa pergunta: um equipamento com vários alarmes pode não representar risco imediato, enquanto outro, aparentemente estável, pode estar em degradação em um ponto crítico da rodovia.

A pergunta central do Challenge é como transformar dados de condição de ativos rodoviários em decisões de manutenção preditiva, rastreáveis e orientadas por risco.

A pesquisa mostrou que o monitoramento desses equipamentos já é uma prática do grupo. Em 2023, a então CCR apresentou um caso de uso em que acompanhava SAT, PMV, Callbox e CFTV com uma ferramenta de monitoramento em rede, desde 2019 [31]. Por isso, a proposta não trata o monitoramento como ponto de partida inexistente. Ela se concentra na etapa seguinte ao monitoramento: um índice único de saúde por equipamento e uma regra clara que combine a condição do equipamento com a importância do local onde ele está instalado. A documentação pública consultada não permite afirmar como essa etapa é realizada hoje nas concessionárias do grupo.

O CMA proposto reúne os dados em uma base única, calcula um índice de saúde de 0 a 100 para cada equipamento, estima a tendência de degradação e recomenda uma ação de manutenção, com a justificativa registrada.

O cenário de exemplo utilizado em todo o documento é um trecho simulado da Rodovia Presidente Castello Branco (SP-280), entre o km 205 e o km 237. A SP-280, do km 129,6 ao km 315, é operada pela SPVias, empresa do grupo Motiva [3]. Todos os valores de equipamentos apresentados são simulados.

## 3. Resultados das três frentes de pesquisa

### 3.1 Frente 1: contexto e problema

Opções de aprofundamento desenvolvidas: **A (análise de equipamentos rodoviários)** e **B (pesquisa de soluções existentes)**.

#### 3.1.1 Equipamentos e sua contribuição

| Equipamento | Função | Contribuição para a segurança e para a continuidade do serviço |
|---|---|---|
| CFTV | Monitoramento visual da rodovia, das vias marginais e das edificações | Permite confirmar ocorrências e acionar o atendimento. É também o meio usado para conferir o funcionamento de outros equipamentos [11][12] |
| PMV | Exibição de mensagens ao usuário em tempo real | Avisa sobre acidentes, obras e condições da pista antes do ponto de decisão do motorista |
| SAT | Contagem de veículos, velocidade e classificação por faixa | Fornece os dados de fluxo usados na operação e em relatórios exigidos pelo contrato de concessão |
| Estação meteorológica (SCA) | Medição de chuva, vento, temperatura, umidade e visibilidade | Sustenta decisões de operação em caso de neblina ou chuva intensa [48] |
| Callbox | Comunicação por voz entre o usuário e o centro de controle | Permite solicitar socorro em trechos sem cobertura de telefonia celular [49] |

Os contratos de concessão detalham requisitos para esses sistemas. Como exemplo de exigência regulatória federal, o Programa de Exploração da Rodovia (PER) da BR-040/GO/MG determina cobertura de CFTV de pelo menos 70% do trecho, PMV em tecnologia LED legível a 300 m a 80 km/h e SAT com medição em todas as faixas, 24 horas por dia [5]. Em São Paulo, a agência reguladora descreve o Callbox como equipamento instalado usualmente a cada quilômetro [10].

#### 3.1.2 Falhas, sinais e impactos da indisponibilidade

| Equipamento | Falhas mais comuns | Informações que revelam o problema | Impacto da indisponibilidade |
|---|---|---|---|
| CFTV | Perda de energia ou de comunicação, imagem bloqueada, borrada ou escura | Estado da comunicação, tempo desde a última imagem, alertas de qualidade da imagem, temperatura interna | O operador deixa de ver o trecho e de confirmar ocorrências |
| PMV | Pontos de LED apagados, falha de fonte, perda de comunicação, superaquecimento | Percentual de pontos com falha, tensão das fontes, temperatura, diferença entre a mensagem enviada e a exibida | O usuário não recebe o alerta. Uma mensagem incompleta pode mudar de sentido |
| SAT | Sensor com defeito, faixa sem contagem, falta de comunicação | Lacunas de contagem, contagem igual a zero em horário de movimento | Perda de dados de fluxo e de relatórios obrigatórios |
| Estação meteorológica | Sensor sujo ou descalibrado, falha de alimentação | Leitura constante, valor fora da faixa esperada, diferença em relação a estações vizinhas | Decisões de operação tomadas sem dado confiável |
| Callbox | Aparelho mudo, ruído, bateria fraca, furto de componentes | Resultado do teste periódico, estado da comunicação, tensão da bateria | O usuário fica sem meio de pedir socorro |

No SAT com sensor instalado no pavimento, o início da falha costuma aparecer como funcionamento intermitente [18]. No Callbox, a fiscalização paulista classifica as falhas de teste em seis causas, entre elas aparelho mudo, ruído e áudio baixo [14].

Além do impacto na segurança, a indisponibilidade tem impacto contratual. O PER da BR-040/GO/MG, usado aqui como exemplo, apresenta dois tipos de limite, conforme o sistema: o período máximo em que um equipamento pode ficar parado e o desempenho mínimo mensal do sistema, calculado pela divisão das horas efetivas de operação pelas horas previstas [5].

| Sistema | Parada máxima em trecho crítico | Parada máxima nos demais trechos | Desempenho mínimo mensal |
|---|---|---|---|
| CFTV | 24 h | 72 h | 99% |
| PMV fixo | 48 h | 72 h | 97% |
| PMV móvel | 6 h | 6 h | não se aplica |
| SAT | 72 h | 72 h | 97% |
| Monitoramento meteorológico | 72 h | 72 h | 97% |

A disponibilidade é auditada todo mês por um verificador independente, em relatório entregue à agência reguladora [8]. Essa rodovia é operada pela concessionária Via Cristais, e não pela Motiva [6]. A tabela foi mantida porque é o documento público mais completo encontrado com limites numéricos por tipo de equipamento, e porque mostra uma ideia aproveitada na proposta: o próprio regulador trata o mesmo equipamento com prazos diferentes conforme a importância do trecho. Os valores de cada contrato da Motiva podem ser diferentes.

#### 3.1.3 Manutenção corretiva, preventiva e preditiva

A norma ABNT NBR 5462, nos itens 2.8.7 a 2.8.9, define a manutenção corretiva como aquela efetuada após a ocorrência de uma pane, a preventiva como aquela efetuada em intervalos predeterminados para reduzir a probabilidade de falha, e a preditiva como aquela baseada na aplicação sistemática de técnicas de análise e supervisão [15].

| Critério | Corretiva | Preventiva | Preditiva |
|---|---|---|---|
| O que dispara a ação | A falha já ocorrida | O calendário ou o tempo de uso | A condição medida do equipamento |
| Vantagem | Menor custo de prevenção | Menor custo de reparo | Melhor equilíbrio entre os dois custos |
| Limitação | Parada inesperada | Troca de peças ainda em bom estado | Exige dados e análise |
| Exemplo em rodovia | Trocar a fonte de um PMV apagado | Limpar a lente das câmeras a cada seis meses | Trocar a bateria de um Callbox quando a tensão indica queda contínua |

A comparação de custos da tabela segue um levantamento da literatura de manutenção preditiva e vale como regra geral, pois o resultado depende do equipamento e da consequência da falha. O mesmo levantamento aponta a manutenção corretiva como inadequada quando a falha gera risco de segurança ou quando o equipamento precisa funcionar 24 horas por dia [16]. Essas duas condições descrevem os equipamentos de rodovia.

Acompanhar a condição de forma contínua permite agir antes da falha, concentrar a equipe de campo onde há necessidade real, reduzir o tempo em que o equipamento fica parado e registrar o histórico que sustenta as decisões. Um guia do órgão rodoviário federal dos Estados Unidos observa que a falha de um equipamento costuma ser percebida no momento em que ele é necessário, que é o pior momento para descobri-la [17].

#### 3.1.4 Aprofundamento A: análise de equipamentos rodoviários

Foram analisados em detalhe o PMV, o CFTV e a estação meteorológica. A escolha considerou a quantidade e a qualidade das fontes técnicas disponíveis para cada equipamento.

**Painel de mensagens variáveis (PMV)**

- **Função e partes.** Informa o usuário em tempo real, com mensagens enviadas pelo centro de controle. Em abril de 2026, a Motiva Sorocabana colocou em operação cinco novos painéis, operados a partir do centro de controle [4]. É formado por módulos de LED, fontes de alimentação redundantes, controlador, sensores de luz e de temperatura, ventiladores e proteção contra surtos elétricos [23].
- **Principais problemas.** Pontos de LED apagados, baixa luminosidade e painel sem comunicação são as falhas registradas na fiscalização [12]. O acúmulo de sujeira nos filtros e a perda gradual de pontos são degradações lentas. A queda de uma das fontes redundantes é um aviso antecipado, porque o painel continua funcionando [23].
- **Dados que podem ser monitorados.** O próprio painel informa erro de comunicação, erro de alimentação, quantidade de pontos com falha, temperatura, falha de ventilador e porta aberta [21]. O manual de um fabricante indica limites práticos, como a falha de ventilador abaixo de 1.000 rotações por minuto [23].
- **Consequências da falha.** O usuário deixa de receber o alerta antes do ponto de decisão. Uma mensagem com caracteres faltando pode mudar de sentido [11].

**Câmeras de monitoramento (CFTV)**

- **Função e partes.** Permite ao operador ver a pista e confirmar ocorrências. É formado por câmera, caixa de proteção, mecanismo de movimentação, enlace de comunicação e alimentação elétrica [17].
- **Principais problemas.** Um estudo de caso em áreas rurais concluiu que os problemas mais comuns em equipamentos de campo estão ligados a energia e a comunicação, e não à falha de componentes [27]. Na imagem, um fabricante descreve quatro degradações que podem ser detectadas automaticamente: imagem bloqueada, redirecionada, borrada e escura [24].
- **Dados que podem ser monitorados.** Estado da comunicação, presença e qualidade da imagem, alertas de degradação da imagem e temperatura interna. A pressão da caixa, o estado do limpador e a corrosão dependem de inspeção em campo [17].
- **Consequências da falha.** Sem a imagem, o operador não confirma a ocorrência. Em São Paulo, a falha de uma câmera com detecção automática de incidentes obriga a concessionária a enviar um veículo de inspeção em até 30 minutos [9]. Como a câmera também é usada para conferir o PMV e a estação meteorológica [12][13], a falha de uma câmera reduz a capacidade de verificar outros equipamentos.

**Estação meteorológica (SCA)**

- **Função e partes.** Mede vento, umidade, chuva, temperatura e visibilidade [13]. É formada por sensores, unidade de processamento, alimentação e comunicação.
- **Principais problemas.** O manual de um sensor de visibilidade alerta que lentes sujas fazem o equipamento informar visibilidade maior que a real [25]. Trata-se de uma falha gradual e perigosa, porque o equipamento continua enviando dados, com aparência de normalidade, enquanto esconde a neblina. Sensores de umidade e partes móveis do medidor de vento têm troca prevista a cada 1 a 3 anos [26].
- **Dados que podem ser monitorados.** A estação informa porta aberta, carga da bateria em percentual e tensão da rede [22]. O sensor de visibilidade informa o nível de sujeira das lentes [25]. A comparação com estações vizinhas ajuda a identificar leituras suspeitas.
- **Consequências da falha.** Em São Paulo, no Sistema Anchieta-Imigrantes, visibilidade abaixo de 100 m aciona a operação em comboio. Na Rodovia dos Tamoios, chuva acima de 100 mm pode levar à interdição [48]. Um dado errado para o lado otimista é mais grave que a ausência de dado.

**O que a análise dos três equipamentos indica**

- As variáveis não têm o mesmo valor para a manutenção. O percentual de pontos com falha, a temperatura interna, a sujeira da lente e a carga da bateria mudam antes da parada. O tempo sem comunicação e a ausência de imagem apenas confirmam que a parada já ocorreu, quando o prazo contratual já está em contagem. Por isso, o índice de saúde proposto na seção 4 inclui uma nota de tendência, que observa as variáveis do primeiro grupo.
- Energia e comunicação são causas de falha comuns a todos os equipamentos [19][27]. O cadastro proposto registra esses dados para qualquer tipo de equipamento.
- A falha silenciosa merece mais atenção. PMV e CFTV falham à vista do operador. Callbox e estação meteorológica podem falhar sem que ninguém perceba. Esse é um dos motivos pelos quais a proposta trata a falta de dado recente como um estado próprio, e não como funcionamento normal.

#### 3.1.5 Aprofundamento B: pesquisa de soluções existentes

Foram analisadas três soluções de categorias diferentes, para que a comparação mostrasse o que cada tipo de ferramenta resolve.

| Solução | Categoria | Funcionalidades | Indicadores | Vantagens | Limitações para o problema da Motiva |
|---|---|---|---|---|---|
| IBM Maximo | Gestão de ativos de grande porte | Cadastro de ativos, ordens de serviço, manutenção preventiva, leitura de sensores e pontuações por ativo | Pontuação de saúde em percentual, criticidade de 1 a 5 e risco [28] | Já calcula saúde, criticidade e risco por ativo e reúne leituras e ordens de serviço no mesmo produto | A criticidade é a prioridade cadastrada do ativo, e não a importância do trecho da rodovia. É um produto pago, por assinatura [29] |
| Zabbix | Monitoramento de equipamentos em rede | Coleta de dados, limites de alerta, notificações, painéis e mapa | Disponibilidade medida em relação a uma meta [30] | Gratuito e de código aberto. Já utilizado em rodovias brasileiras [31][32] | Não gerencia a manutenção, não calcula índice de saúde e não ordena por impacto no trecho |
| Fracttal One | Gestão de manutenção | Ordens de serviço, planos preventivos, aplicativo de campo e painéis | Tempo médio entre falhas, tempo médio de reparo e disponibilidade [33] | Indicadores bem documentados pelo fabricante | Não foram encontradas menções a índice de saúde nem a priorização por importância do local |

A fórmula de risco do IBM Maximo é pública: risco = ((100 − saúde) / 100) × criticidade [28]. Ela mostra que a ideia de combinar a saúde do equipamento com uma medida de importância já existe no mercado.

As limitações indicadas na tabela foram identificadas a partir da documentação pública de cada solução. A ausência de um recurso na documentação aberta não comprova que ele não exista.

**O que a comparação indica**

| O que o CMA se propõe a fazer | Situação nas soluções analisadas |
|---|---|
| Índice de saúde de 0 a 100 por equipamento | Apenas o IBM Maximo documenta uma pontuação de saúde |
| Índice construído com sinais próprios de equipamentos de rodovia | Nenhuma oferece pronto. Exigiria configuração específica |
| Combinação da condição com a importância do local | Nenhuma ordena os equipamentos pelo risco do trecho |
| Monitoramento e gestão da manutenção no mesmo lugar | O IBM Maximo reúne os dois. A ferramenta de rede conhece o estado atual, e o sistema de gestão de manutenção conhece o histórico de ordens de serviço |
| Regras de prioridade próprias de rodovia, com prazos por tipo de equipamento e por trecho | Não foram encontradas na documentação consultada |

A partir dessa comparação, entendemos que o diferencial do CMA não está em coletar dados nem em registrar ordens de serviço, funções que o mercado já oferece. O diferencial está na regra de decisão voltada à rodovia. O CMA pode funcionar como uma camada de análise sobre os dados que já são coletados, devolvendo o índice de saúde e a fila de prioridades.

### 3.2 Frente 2: base técnica e organização dos dados

Opções de aprofundamento desenvolvidas: **A (estruturação dos dados)** e **B (algoritmo de classificação)**. O modelo de índice de saúde, que corresponde à opção C, também foi desenvolvido e está apresentado na seção 4, por ser a base dos indicadores do projeto.

#### 3.2.1 Cadastro e histórico dos equipamentos

O cadastro guarda o que muda pouco. O histórico guarda o que acontece com o equipamento ao longo do tempo.

| Grupo | Informações | Finalidade |
|---|---|---|
| Identificação | Código único, tipo, fabricante, modelo, número de série, data de instalação | Localizar o equipamento sem ambiguidade |
| Localização | Rodovia, quilômetro, sentido, latitude e longitude | Posicionar o equipamento no trecho e no mapa |
| Dados técnicos | Vida útil esperada, intervalo de manutenção preventiva | Calcular as notas de vida útil e de manutenção |
| Criticidade do local | Nível (baixa, média ou alta) e justificativa | Medir a consequência de uma falha naquele ponto |
| Condição operacional | Situação atual, tempo de funcionamento, disponibilidade em 30 dias, última comunicação | Conhecer o estado presente |
| Leituras | Data e hora, variável, valor, unidade, qualidade do dado | Acompanhar a evolução das medidas |
| Alarmes e ocorrências | Data e hora, código, severidade, descrição, data de normalização | Contar e qualificar os problemas |
| Inspeções | Data e hora, responsável, resultado, observação | Registrar o que só pode ser visto em campo |
| Manutenções | Tipo, abertura e fechamento da ordem de serviço, causa, ação realizada | Saber o que já foi feito e quando |
| Índice de saúde | Data do cálculo, valor, classe e motivo | Formar o histórico usado na análise de tendência |

O código do equipamento segue o padrão `TIPO-RODOVIA-KM`, como em `CFTV-SP280-KM219`. Quando há mais de um equipamento do mesmo tipo no mesmo quilômetro, acrescenta-se o sentido ou um número de ordem, como em `CFTV-SP280-KM219-L`. O código identifica a posição na rodovia. A troca física do aparelho é registrada como manutenção, com o novo número de série, e o histórico da posição é preservado. A situação pode ser operando, degradado, inoperante ou em manutenção.

O registro de cada parada guarda o sistema afetado, a data e a hora de início e de fim, o motivo e as observações. Esses são os mesmos campos que a agência reguladora federal solicita às concessionárias nos registros de inoperância [7], o que facilita o uso dos dados do CMA em relatórios.

Três conceitos são mantidos separados em todo o projeto, porque respondem a perguntas diferentes:

- **Condição do equipamento:** como ele está agora.
- **Severidade da ocorrência:** qual a gravidade de um problema registrado.
- **Criticidade do local:** qual a consequência de uma falha naquele ponto da rodovia.

#### 3.2.2 Estruturas de dados, busca e ordenação

| Necessidade | Estrutura | Operação e custo |
|---|---|---|
| Encontrar um equipamento pelo código | Dicionário com o código como chave | Consulta direta, de custo constante em média [46] |
| Percorrer todos os equipamentos para um filtro | Lista | Busca sequencial, de custo proporcional ao número de itens |
| Consultar o histórico de um período | Lista ordenada pela data do evento | Busca binária para localizar o início do período, de custo logarítmico, mais a leitura dos registros encontrados [47][46] |
| Montar a fila de manutenção | Lista ordenada por uma chave composta | Ordenação, de custo n log n [47] |
| Detectar registros repetidos | Conjunto de chaves já vistas | Verificação de pertencimento |

A busca binária só pode ser usada porque o histórico é mantido em ordem pela data do evento. A busca sequencial continua necessária nos filtros, em que qualquer campo pode ser o critério. O dicionário foi escolhido para o cadastro porque a consulta por código é a operação mais frequente do sistema.

Exemplo simplificado de ordenação da fila, com três dos critérios descritos na seção 6.4, em Python:

```python
fila = [
    {"codigo": "PMV-SP280-KM205", "nivel_acao": 2, "criticidade": 3, "indice": 64.33},
    {"codigo": "SAT-SP280-KM237", "nivel_acao": 2, "criticidade": 1, "indice": 28.00},
    {"codigo": "CFTV-SP280-KM219", "nivel_acao": 0, "criticidade": 2, "indice": 85.60},
]

def chave_da_fila(item):
    # maior nível de ação primeiro, depois maior criticidade, depois menor índice
    return (-item["nivel_acao"], -item["criticidade"], item["indice"])

fila_ordenada = sorted(fila, key=chave_da_fila)
```

#### 3.2.3 Algoritmos para analisar os registros

O processamento dos dados de um equipamento segue oito etapas: recebimento, validação, tratamento de dados ausentes, cálculo, comparação com limites, classificação com o motivo, registro e apoio à decisão.

| Recurso de programação | Uso no CMA |
|---|---|
| Estruturas condicionais | Validar um registro, comparar um valor com seu limite e escolher a classe do equipamento |
| Repetições | Percorrer os alarmes de um período, somar leituras e calcular médias |
| Funções | Isolar cada cálculo, como a nota de disponibilidade ou a carga de alarmes, para que possa ser testado separadamente |

Um dado ausente não é convertido em zero. Ele é marcado como ausente e, quando impede o cálculo, o equipamento recebe a classe Desconhecido.

Além do índice de saúde, cada tipo de equipamento tem um indicador próprio, que alimenta a nota de tendência:

| Equipamento | Indicador | Cálculo |
|---|---|---|
| CFTV | Cobertura de gravação | Segundos gravados com sucesso divididos pelos segundos esperados, vezes 100 |
| PMV | Pontos com falha | Pontos de LED com falha divididos pelo total de pontos, vezes 100 |
| SAT | Leituras válidas | Registros válidos divididos pelos registros esperados, vezes 100 |
| Estação meteorológica | Desvio do sensor | Diferença entre o valor medido e o valor de referência, sem considerar o sinal |
| Callbox | Autonomia da bateria | Horas de funcionamento sem recarga, medidas no teste periódico do equipamento |

#### 3.2.4 Aprofundamento A: estruturação dos dados

![Organização dos dados do CMA](images/modelo_dados.png)

Os registros são organizados em torno de dois cadastros, o do local e o do equipamento, e de cinco históricos ligados ao equipamento pelo código. A criticidade pertence ao local, e não ao equipamento, porque a consequência de uma falha depende do ponto da rodovia.

Exemplos de registros simulados:

```json
{
  "id_equipamento": "PMV-SP280-KM205",
  "tipo": "PMV",
  "local": {"rodovia": "SP-280", "km": 205, "sentido": "Leste", "criticidade": "alta",
            "justificativa": "trecho de serra, sem outro painel próximo"},
  "data_instalacao": "2020-11-10",
  "vida_util_anos": 10,
  "intervalo_preventiva_dias": 180,
  "situacao": "degradado"
}
```

```json
{
  "id_equipamento": "PMV-SP280-KM205",
  "data_hora": "2026-12-01 14:30",
  "categoria": "leitura",
  "variavel": "pontos_com_falha",
  "valor": 4.2,
  "unidade": "%",
  "qualidade": "bom"
}
```

Uma leitura de tensão da bateria do `CBX-SP280-KM212` segue o mesmo formato, com a variável `tensao_bateria`, o valor 11,22 e a unidade V.

**Consulta dos dados**

| Pergunta | Como é respondida |
|---|---|
| Qual a situação do equipamento `CFTV-SP280-KM219`? | Consulta direta ao dicionário de equipamentos pelo código |
| Quais equipamentos existem entre o km 210 e o km 220? | Busca sequencial na lista de equipamentos, com filtro por quilômetro |
| Quais alarmes o PMV do km 205 teve nos últimos 7 dias? | Busca binária no histórico do equipamento, ordenado por data |

**Atualização dos dados**

O histórico nunca é apagado nem alterado. Cada nova leitura, alarme, inspeção ou manutenção é inserida no histórico do equipamento na posição correspondente à data do evento, para que ele permaneça ordenado mesmo quando um registro chega com atraso. A data de recebimento é guardada em campo próprio. Quando a situação de um equipamento muda, o valor atual do cadastro é atualizado e a mudança é registrada no histórico, com data e motivo. Como cada registro guarda a data do evento e a data de recebimento, é possível explicar qualquer índice calculado no passado a partir dos dados que existiam naquele momento.

#### 3.2.5 Aprofundamento B: algoritmo de classificação

![Classificação da condição de um equipamento](images/fluxograma_classificacao.png)

**Variáveis utilizadas**

| Variável | Unidade | Origem |
|---|---|---|
| Disponibilidade em 30 dias | % | Histórico de comunicação |
| Alarmes em 7 dias, por severidade | quantidade | Histórico de alarmes |
| Piora do indicador do equipamento, definida na seção 4.1 | proporção | Histórico de leituras |
| Dias desde a última manutenção preventiva | dias | Histórico de manutenções |
| Intervalo de manutenção preventiva | dias | Cadastro |
| Idade e vida útil esperada | anos | Cadastro |
| Tempo desde a última leitura | horas | Histórico de leituras |

**Regras de decisão**

1. Se a última leitura tem mais de 24 horas, ou se há menos de 14 leituras válidas nos últimos 30 dias, a classe é **Desconhecido**. O motivo registrado é a falta de dado suficiente ou recente.
2. Caso contrário, calcula-se o índice de saúde, conforme a seção 4.
3. Índice maior ou igual a 75: classe **Normal**.
4. Índice maior ou igual a 50 e menor que 75: classe **Atenção**.
5. Índice menor que 50: classe **Crítico**.
6. A classe é registrada com o motivo principal, que é a nota mais baixa entre as cinco que formam o índice. As demais notas abaixo de 0,50 são registradas como fatores secundários.

**Resultados esperados**

| Equipamento simulado | Índice | Classe esperada | Motivo principal | Fatores secundários |
|---|---|---|---|---|
| CFTV-SP280-KM219 | 85,60 | Normal | Alarmes (0,70) | Nenhum |
| CBX-SP280-KM212 | 82,40 | Normal | Tendência (0,40) | Nenhum |
| PMV-SP280-KM205 | 64,33 | Atenção | Tendência (0,30) | Vida útil (0,40) |
| SAT-SP280-KM237 | 28,00 | Crítico | Vida útil (0,125) | Tendência (0,20), disponibilidade (0,30), manutenção (0,33) e alarmes (0,35) |
| Equipamento sem leitura há 30 horas | não calculado | Desconhecido | Dado desatualizado | Não se aplica |

### 3.3 Frente 3: arquitetura e inteligência de decisão

Opções de aprofundamento desenvolvidas: **A (regras de diagnóstico e priorização)** e **B (análise de tendências e previsão)**. O diagrama da arquitetura, que corresponde à opção C, também foi elaborado e está na seção 5.

#### 3.3.1 Camadas e funcionalidades do CMA

A norma ISO 13374, que trata do processamento de dados no monitoramento de condição, organiza o caminho do dado em seis blocos: aquisição, manipulação, detecção de estado, avaliação de saúde, avaliação de prognóstico e geração de recomendação [35]. Um padrão aberto derivado dessa norma acrescenta a apresentação como etapa própria [36]. Na arquitetura de referência de transportes dos Estados Unidos, o módulo de manutenção de equipamentos de campo coleta dados de estado e de falha e reúne tudo em uma visão única das necessidades de reparo [37].

Com base nessas referências, o CMA foi organizado em seis camadas: aquisição, padronização e validação, base única, diagnóstico, priorização e apresentação. A priorização foi mantida como camada própria porque a definição das prioridades é citada de forma explícita no desafio e porque separa duas perguntas diferentes: como o equipamento está e o que deve ser feito primeiro. O detalhamento está na seção 5.

#### 3.3.2 Combinação de condição, risco de falha e criticidade

A literatura de manutenção trata o risco como a combinação da chance de falha com a consequência da falha. Essa é a estrutura da fórmula de risco do IBM Maximo [28]. O guia de manutenção centrada em confiabilidade da NASA organiza as prioridades de atendimento em níveis, da emergência à ação adiável, conforme a consequência da falha, e reduz a prioridade quando há redundância [34].

Seguindo essa lógica, o CMA trabalha com três grandezas separadas:

| Grandeza | Pergunta que responde | Escala |
|---|---|---|
| Condição | Como o equipamento está agora? | Índice de saúde de 0 a 100 |
| Risco de falha | Há sinais de que o equipamento caminha para uma falha? | Pontuação de 0 a 100 |
| Criticidade | Qual a consequência de uma falha neste local? | Baixa, média ou alta |

A primeira versão do modelo aplicava a criticidade dentro do próprio índice de saúde. Ao testar com os equipamentos simulados, observamos dois efeitos indesejados: equipamentos no mesmo estado recebiam índices diferentes, e um sensor de tráfego em local de baixa importância ficava à frente de um painel instalado em trecho de serra. Por isso, a criticidade foi retirada do índice e passou a atuar apenas na etapa de priorização. As regras estão na seção 6.

#### 3.3.3 Apresentação dos resultados aos gestores

Os resultados são apresentados em um painel com seis visualizações, entre elas os gráficos de tendências, a comparação dos índices de saúde e a localização dos equipamentos no trecho. A proposta do painel está na seção 7.

#### 3.3.4 Aprofundamento A: regras de diagnóstico e priorização

Foram avaliadas duas formas de combinar as três grandezas.

| Critério de comparação | Matriz de decisão | Índice numérico de prioridade |
|---|---|---|
| Como funciona | Uma tabela cruza a classe de condição com a criticidade e devolve a ação | Uma fórmula combina saúde, risco e criticidade em uma nota |
| Facilidade de explicar | Alta. Cada célula é uma frase | Baixa. O número não tem significado próprio |
| Empates | Frequentes, resolvidos por critérios de desempate | Raros |
| Caso grave | Fica visível na célula | Pode ficar escondido na média |
| Estabilidade | A ação não depende de pesos numéricos | A ordem da fila muda conforme o peso dado à criticidade |

O índice numérico testado foi P = [0,5 × (100 − índice de saúde) + 0,5 × risco] × K, em que K é o peso da criticidade do local. O teste com o painel da serra (criticidade alta) e o sensor de tráfego (criticidade baixa) mostrou que a ordem depende do valor de K:

| Pesos K para criticidade baixa, média e alta | P do PMV-SP280-KM205 | P do SAT-SP280-KM237 | Primeiro da fila |
|---|---|---|---|
| 0,5, 0,75 e 1,0 | 43,00 | 37,38 | PMV |
| 0,6, 0,8 e 1,0 | 43,00 | 44,85 | SAT |

Uma pequena mudança nos pesos inverte a fila. A matriz não usa esses pesos, e por isso não apresenta essa variação. Ela tem outro efeito, o dos limites entre classes, tratado na seção 10. Adotamos a matriz de decisão, por ser mais fácil de justificar a um gestor e por não esconder casos graves. As regras completas e os exemplos de aplicação estão na seção 6.

#### 3.3.5 Aprofundamento B: análise de tendências e previsão

A regressão linear simples descreve a relação entre duas variáveis por meio de uma reta, y = a + b·x, cujos coeficientes são calculados pelo método dos mínimos quadrados, que escolhe a reta com a menor soma dos quadrados das diferenças entre os valores medidos e os valores da reta [40][41].

**Variáveis no CMA**

| Elemento | Definição | Significado para a manutenção |
|---|---|---|
| x | Tempo, em semanas desde o início da série | Eixo sobre o qual a degradação é acompanhada |
| y | Indicador de condição do equipamento | O que se deseja acompanhar |
| b | Coeficiente angular da reta | Velocidade de degradação, na unidade de y por semana |
| a | Valor da reta quando x é zero | Nível estimado do indicador no início da série |
| R² | Parte da variação de y explicada pela reta, de 0 a 1 | Indica se a tendência é consistente ou se há apenas oscilação |

**Fórmulas**

- b = Sxy / Sxx, em que Sxy = Σxy − (Σx · Σy) / n e Sxx = Σx² − (Σx)² / n
- a = média de y − b · média de x
- R² = (b · Sxy) / Syy, em que Syy = Σy² − (Σy)² / n
- Semana em que a reta atinge um limite L: x = (L − a) / b

**Exemplo 1: tensão da bateria de um Callbox, com degradação clara**

| Semana | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Tensão (V) | 12,40 | 12,31 | 12,18 | 12,10 | 11,95 | 11,90 | 11,74 | 11,68 | 11,52 | 11,47 | 11,33 | 11,22 |

Com n = 12, Σx = 66, Σy = 141,80, Σxy = 764,58 e Σx² = 506, obtém-se Sxy = −15,32 e Sxx = 143. O resultado é b = −0,1071 V por semana, a = 12,4059 V e R² = 0,997.

![Tendência da tensão da bateria do Callbox](images/tendencia_callbox.png)

A bateria perde em média cerca de 0,107 V por semana, e a reta explica 99,7% da variação. A reta atinge o limite de alerta de 11,0 V na semana 13,1, ou seja, cerca de duas semanas após a última medição. O limite de 10,5 V corresponde à tensão final de descarga usual de uma bateria de chumbo-ácido de 12 V [45]. O limite de alerta de 11,0 V foi definido como margem para o agendamento da troca. O tipo de bateria dos Callbox da Motiva não é conhecido, e por isso esses valores são premissas do exemplo.

**Exemplo 2: perda de pacotes de uma câmera, sem tendência**

As dez leituras semanais, em percentual, foram 1,0, 1,2, 0,9, 1,1, 0,8, 1,1, 1,0, 0,9, 1,2 e 1,1. O resultado é b = 0,0055 ponto percentual por semana e R² = 0,015. A inclinação é praticamente nula e a reta explica apenas 1,5% da variação. O indicador oscila sem tendência, e nenhuma projeção é feita.

**Exemplo 3: índice de saúde de um PMV em queda**

Os dez valores semanais do índice foram 82, 81, 79, 78, 75, 74, 71, 69, 67 e 64. O resultado é b = −2,01 pontos por semana, a = 83,05 e R² = 0,988. A reta atinge o limite de 75 na semana 4, e a primeira leitura abaixo dele ocorre na semana 5. Mantido o ritmo, o índice chegaria ao limite de 50 cerca de sete semanas após a última medição.

Os três exemplos foram calculados manualmente e conferidos com a função de regressão linear da biblioteca padrão do Python [42].

**Como o resultado apoia a decisão**

| Situação | Sinal de tendência |
|---|---|
| Indicador já além do limite, com qualquer número de medições | Limite atingido |
| Menos de 8 medições semanais | Dados insuficientes |
| R² menor que 0,50, ou série sem variação | Sem tendência linear confiável |
| Inclinação no sentido favorável, com R² de 0,50 ou mais | Sem piora |
| Limite previsto para até 4 semanas | Piora rápida |
| Limite previsto para mais de 4 semanas | Piora lenta |

O sinal "Sem tendência linear confiável" não significa que o equipamento está bem. Ele indica apenas que a reta não descreve os dados, o que pode ocorrer com leituras irregulares ou com uma mudança brusca. Nesses casos, a condição continua sendo avaliada pelo índice de saúde.

O sinal de tendência é exibido ao gestor junto com o tempo estimado até o limite, contado a partir da última medição. Esse tempo indica a janela disponível para planejar a intervenção. A regressão é recalculada a cada nova medição semanal, e o equipamento com sinal de piora rápida é reavaliado nessa mesma frequência.

**Cuidados no uso do método**

A projeção além dos dados observados é o ponto mais frágil do método, e um único valor muito diferente dos demais pode alterar bastante a reta [43]. A degradação real nem sempre é linear [44]. Por esses motivos, a projeção só é exibida quando há pelo menos 8 medições semanais e R² de 0,50 ou mais, é tratada como estimativa, e a série é reiniciada após cada manutenção, porque a troca de uma peça interrompe a tendência anterior.

## 4. Dados e indicadores de condição

### 4.1 Índice de saúde

O índice de saúde mede a condição do equipamento em uma escala de 0 a 100, em que valores maiores indicam melhor condição. Ele é igual a 100 vezes a média ponderada de cinco notas, cada uma de 0 a 1.

| Nota | O que mede | Cálculo | Peso |
|---|---|---|---|
| Disponibilidade | Tempo em funcionamento nos últimos 30 dias | (disponibilidade − 90) / 10 | 0,30 |
| Alarmes | Carga de alarmes nos últimos 7 dias | 1 − carga / 20, com carga = leves × 1 + moderados × 3 + críticos × 5 | 0,25 |
| Tendência | Piora recente do indicador do equipamento | 1 − piora / 0,5 | 0,20 |
| Manutenção | Situação da manutenção preventiva | 1 se estiver em dia. Caso contrário, 1 − (r − 1), com r = dias desde a preventiva / intervalo previsto | 0,15 |
| Vida útil | Idade em relação à vida útil esperada | 1 − idade / vida útil | 0,10 |

Todas as notas são limitadas ao intervalo de 0 a 1. O índice é igual a 100 vezes a soma das notas multiplicadas pelos pesos.

A disponibilidade recebeu o maior peso porque é a medida usada nos contratos de concessão. A carga de alarmes dá mais peso aos alarmes críticos, para que um alarme grave conte mais que vários leves.

**Como a piora é calculada.** A piora é a variação relativa do indicador próprio do equipamento, apresentado na seção 3.2.3, no sentido desfavorável:

- compara-se a média das 7 leituras diárias mais recentes com a média de todas as leituras dos últimos 30 dias
- quando um valor maior é pior, como no percentual de pontos com falha, piora = (média recente − média do período) / média do período
- quando um valor menor é pior, como na autonomia da bateria, piora = (média do período − média recente) / média do período
- resultado negativo indica melhora e é tratado como 0
- se a média do período for zero, a piora é zero, porque todas as leituras do período são iguais a zero
- leituras marcadas com qualidade ruim não entram nas médias

São necessárias pelo menos 14 leituras válidas nos últimos 30 dias. Com menos que isso, a classe é Desconhecido. Quando há 8 ou mais medições semanais e a reta se ajusta bem aos dados, o sinal de tendência da regressão linear da seção 3.3.5 é apresentado junto com a nota.

| Classe | Faixa do índice |
|---|---|
| Normal | 75 ou mais |
| Atenção | De 50 a menos de 75 |
| Crítico | Menos de 50 |
| Desconhecido | Dado insuficiente ou desatualizado |

A classificação de equipamentos de rodovia em faixas de condição é uma prática adotada por órgãos de transporte, que também publicam medidas de disponibilidade e de confiabilidade em painéis [20].

### 4.2 Aplicação em equipamentos simulados

| Equipamento | Disponibilidade | Alarmes (leves, moderados, críticos) | Piora | Preventiva (dias / intervalo) | Idade / vida útil | Índice | Classe |
|---|---|---|---|---|---|---|---|
| CFTV-SP280-KM219 | 99,2% | 6, 0, 0 | 0,05 | 60 / 180 | 2 / 8 | 85,60 | Normal |
| CBX-SP280-KM212 | 99,8% | 0, 0, 0 | 0,30 | 150 / 180 | 5 / 10 | 82,40 | Normal |
| PMV-SP280-KM205 | 97,0% | 1, 1, 0 | 0,35 | 200 / 180 | 6 / 10 | 64,33 | Atenção |
| SAT-SP280-KM237 | 93,0% | 2, 2, 1 | 0,40 | 300 / 180 | 7 / 8 | 28,00 | Crítico |
| SCA-SP280-KM208 | 98,0% | 2, 1, 0 | 0,40 | 270 / 180 | 4 / 10 | 60,25 | Atenção |
| CFTV-SP280-KM206 | 96,5% | 0, 1, 2 | 0,20 | 100 / 180 | 3 / 8 | 61,50 | Atenção |

Os valores de piora da tabela são entradas simuladas para cada equipamento. No Callbox, a piora de 0,30 representa perda de autonomia da bateria. O exemplo de regressão da seção 3.3.5 usa a tensão da mesma bateria, que é medida de forma contínua e varia em escala menor.

Cálculo detalhado do PMV-SP280-KM205:

- Disponibilidade: (97,0 − 90) / 10 = 0,700
- Alarmes: carga = 1 × 1 + 1 × 3 = 4, nota = 1 − 4 / 20 = 0,800
- Tendência: 1 − 0,35 / 0,5 = 0,300
- Manutenção: r = 200 / 180 = 1,111, nota = 1 − 0,111 = 0,889
- Vida útil: 1 − 6 / 10 = 0,400
- Índice = 100 × (0,30 × 0,700 + 0,25 × 0,800 + 0,20 × 0,300 + 0,15 × 0,889 + 0,10 × 0,400) = 64,33

### 4.3 Risco de falha

O risco de falha é uma pontuação de 0 a 100 que reúne os sinais que costumam anteceder uma falha. Valores maiores indicam mais sinais de risco. A pontuação não é uma probabilidade, porque não dispomos de histórico real de falhas para calibrá-la.

Risco = 100 × (0,5 × tendência de piora + 0,3 × atraso da preventiva + 0,2 × vida útil consumida)

Os três fatores variam de 0 a 1 e são o complemento das notas correspondentes do índice de saúde:

- tendência de piora = piora / 0,5
- atraso da preventiva = r − 1, com r = dias desde a preventiva / intervalo previsto. Vale 0 quando a preventiva está em dia
- vida útil consumida = idade / vida útil

Para o PMV-SP280-KM205: risco = 100 × (0,5 × 0,700 + 0,3 × 0,111 + 0,2 × 0,600) = 50,33.

A tendência recebeu o maior peso porque é uma degradação observada no próprio equipamento. A idade recebeu o menor peso porque, em equipamentos eletrônicos, a maior parte das falhas não está ligada à idade [34]. Os alarmes não entram no risco, porque descrevem o presente e já fazem parte do índice de saúde.

| Classe de risco | Faixa |
|---|---|
| Baixo | Menos de 30 |
| Médio | De 30 a menos de 60 |
| Alto | 60 ou mais |

### 4.4 Indicadores de gestão

| Indicador | Definição |
|---|---|
| Disponibilidade | Capacidade de um item estar em condições de executar sua função em um dado instante ou intervalo de tempo [15]. No cálculo contratual, horas efetivas de operação divididas pelas horas previstas no mês [5] |
| Tempo médio entre falhas | Tempo de funcionamento dividido pelo número de falhas [15] |
| Tempo médio de reparo | Tempo total de restabelecimento dividido pelo número de reparos [15] |
| Margem até o limite | Limite de parada do contrato menos as horas em que o equipamento já está parado |

## 5. Arquitetura do CMA

![Arquitetura do CMA](images/arquitetura_cma.png)

| Camada | Responsabilidade | Entradas | Saídas |
|---|---|---|---|
| 1. Aquisição | Receber os dados das fontes e registrar a origem e o horário | Alarmes, leituras, ordens de serviço e registros de inspeção | Registros brutos identificados |
| 2. Padronização e validação | Unificar códigos, unidades e severidades, conferir campos e marcar a qualidade de cada dado | Registros brutos | Registros padronizados |
| 3. Base única | Guardar o cadastro, o histórico e os índices calculados | Registros padronizados e resultados das camadas 4 e 5 | Consultas por equipamento, tipo, trecho e período |
| 4. Diagnóstico | Calcular o índice de saúde, classificar a condição com o motivo, calcular o risco de falha e a tendência | Histórico do equipamento | Índice, classe, motivo, risco e sinal de tendência |
| 5. Priorização | Aplicar as regras e montar a fila de manutenção | Classe, risco, criticidade e ordens de serviço abertas | Fila com a ação recomendada e a justificativa |
| 6. Apresentação | Mostrar os resultados ao gestor | Base única e fila | Painel operacional |

**Fluxo de informações**

1. Os equipamentos e as equipes de campo geram dados em quatro fontes: sistemas de alarme, equipamentos, planilhas de ordens de serviço e registros de inspeção.
2. A camada de aquisição recebe cada registro e anota a origem e o horário.
3. A camada de padronização converte códigos, unidades e severidades para um formato único e marca a qualidade de cada dado como bom, ruim ou indeterminado, conforme a amostra consultada da ISO 13374 [35].
4. A base única guarda o cadastro e o histórico.
5. A camada de diagnóstico calcula o índice de saúde, define a classe e calcula o risco de falha e a tendência.
6. O índice, a classe, o risco e a tendência voltam para a base, formando o histórico de índices.
7. A camada de priorização combina a condição, o risco e a criticidade e monta a fila de manutenção.
8. A camada de apresentação mostra o painel ao gestor.
9. O gestor decide e abre a ordem de serviço, que retorna ao CMA como novo dado.

## 6. Regras de diagnóstico, classificação e priorização

![Recomendação de manutenção](images/fluxograma_priorizacao.png)

### 6.1 Classificação da criticidade do local

A criticidade é definida por quatro perguntas, respondidas com sim ou não:

1. O trecho tem serra, neblina frequente ou histórico de acidentes?
2. Não existe outro equipamento de mesma função que cubra o ponto?
3. O volume de tráfego é alto?
4. O contrato trata o trecho como crítico, ou o equipamento atende diretamente a emergências?

Três ou quatro respostas afirmativas resultam em criticidade alta, duas em média, e uma ou nenhuma em baixa.

### 6.2 Ações recomendadas

| Nível | Ação | Significado | Prazo |
|---|---|---|---|
| 0 | Monitorar | Sem ordem de serviço. Reavaliação a cada atualização dos dados | Contínuo |
| 1 | Inspecionar | Verificação remota ou em campo para confirmar o diagnóstico | Até 7 dias |
| 2 | Programar manutenção | Abertura de ordem de serviço na próxima janela planejada | Até 30 dias |
| 3 | Priorizar atendimento | Atendimento antes dos demais | Início em até 24 horas |

### 6.3 Matriz de decisão

| Condição | Criticidade baixa | Criticidade média | Criticidade alta |
|---|---|---|---|
| Normal | Monitorar | Monitorar | Monitorar |
| Atenção | Inspecionar | Inspecionar | Programar manutenção |
| Crítico | Programar manutenção | Priorizar atendimento | Priorizar atendimento |
| Desconhecido | Inspecionar | Inspecionar | Priorizar atendimento |

Se o risco de falha for alto e a criticidade for média ou alta, a ação sobe um nível, até o máximo de Priorizar atendimento.

### 6.4 Regras complementares

As regras são aplicadas nesta ordem, a mesma da figura:

1. **Ordem de serviço aberta.** O equipamento aparece como Em atendimento, com o prazo da ordem, e não recebe nova recomendação, para evitar ordens duplicadas.
2. **Equipamento inoperante.** Recebe a ação Priorizar atendimento. Se estiver em local de criticidade alta, vai para o início da fila, qualquer que seja o índice. O serviço deve ser restabelecido dentro da margem restante até o limite contratual. Quando essa margem é menor que 24 horas, o atendimento começa de imediato.
3. **Condição Desconhecido.** O índice e o risco não são calculados. A ação da matriz serve para confirmar se a falha é do equipamento ou da comunicação.
4. **Demais casos.** Aplica-se a matriz e, em seguida, o aumento por risco alto.

**Ordem da fila.** Equipamentos inoperantes em local de criticidade alta vêm primeiro e, entre eles, o de menor margem até o limite contratual. Os demais seguem por maior nível de ação, depois maior criticidade, depois menor índice de saúde, depois menor margem até o limite contratual. Para um equipamento que ainda está em operação, a margem é o próprio limite. Equipamentos sem índice calculado vêm antes dos que têm índice, dentro do mesmo nível e da mesma criticidade. Equipamentos sem limite contratual conhecido vêm por último no desempate.

### 6.5 Exemplos de aplicação

| Posição | Equipamento | Criticidade | Índice e classe | Risco | Ação recomendada | Justificativa |
|---|---|---|---|---|---|---|
| 1 | CFTV-SP280-KM206 | Alta | 61,50, Atenção | 27,50, Baixo | Priorizar atendimento | Inoperante há 10 horas em local de criticidade alta |
| 2 | SCA-SP280-KM208 | Alta | 60,25, Atenção | 63,00, Alto | Priorizar atendimento | Atenção em local de criticidade alta, com risco alto |
| 3 | PMV-SP280-KM205 | Alta | 64,33, Atenção | 50,33, Médio | Programar manutenção | Atenção em local de criticidade alta |
| 4 | SAT-SP280-KM237 | Baixa | 28,00, Crítico | 77,50, Alto | Programar manutenção | Crítico em local de criticidade baixa, com outro sensor a 4 km |
| 5 | CBX-SP280-KM212 | Alta | 82,40, Normal | 40,00, Médio | Monitorar | Condição normal |
| 6 | CFTV-SP280-KM219 | Média | 85,60, Normal | 10,00, Baixo | Monitorar | Condição normal |

O primeiro exemplo mostra a importância da regra para equipamentos inoperantes. Pelos números, a câmera do km 206 seria tratada como um caso de rotina, com manutenção em até 30 dias. Com a regra, ela vai para o topo da fila. Usando como referência o limite de 24 horas do exemplo regulatório da seção 3.1.2, restariam 14 horas para restabelecer o serviço.

O quarto exemplo mostra o efeito da criticidade. O sensor de tráfego está em condição muito pior que o painel, mas fica depois dele na fila, porque há outro sensor próximo e a consequência da falha é menor. Ele não é esquecido: recebe a mesma ação de programar manutenção.

O quinto exemplo mostra um limite reconhecido da regra. O Callbox do km 212 está em condição normal e recebe a ação Monitorar, embora a análise de tendência da seção 3.3.5 indique queda contínua da tensão da bateria. Por isso, o sinal de piora rápida é exibido ao gestor ao lado da ação recomendada, e o equipamento é reavaliado a cada medição semanal.

## 7. Painel operacional

O painel foi planejado para ser lido em três passos: visão geral, comparação e detalhe. Essa organização segue a recomendação de que um painel mostre em uma única tela o que precisa de atenção e permita chegar ao detalhe em seguida [38]. A classe de cada equipamento aparece sempre escrita, porque a cor não deve ser o único meio de transmitir uma informação [39].

| Visualização | O que mostra | Pergunta do gestor | Forma |
|---|---|---|---|
| Situação geral | Quantidade de equipamentos em cada classe e índice médio do trecho | Como está o trecho hoje? | Indicadores numéricos |
| Localização dos equipamentos | Cada equipamento em sua posição, por quilômetro e sentido, com a classe | Onde estão os problemas? | Mapa linear por quilômetro |
| Comparação dos índices de saúde | Índice de cada equipamento e média por tipo | Quais equipamentos estão piores? | Barras horizontais ordenadas, com os limites 50 e 75 |
| Tendências | Evolução do indicador e reta ajustada | Está piorando? Quando atinge o limite? | Pontos medidos, reta e limite |
| Fila de prioridade | Equipamentos na ordem de atendimento, com ação e justificativa | O que atender primeiro, e por quê? | Tabela ordenada |
| Detalhe do equipamento | Cadastro, índice, classe, motivo, tendência e últimos eventos | O que aconteceu com este equipamento? | Ficha |

A localização foi planejada como um mapa linear por quilômetro e por sentido, porque essa é a forma como uma rodovia é administrada e porque não depende de serviços externos de mapa. No esboço abaixo, o sentido foi omitido para simplificar. Ao selecionar um equipamento na fila ou no mapa, o gestor abre a ficha de detalhe.

Esboço da tela:

```text
+==============================================================================+
| CMA  Centro Inteligente de Monitoramento de Ativos    SP-280  km 205 a 237   |
+==============================================================================+
| SITUAÇÃO GERAL                                                               |
|   Equipamentos: 6    Normal: 2    Atenção: 3    Crítico: 1                   |
+--------------------------------------+---------------------------------------+
| LOCALIZAÇÃO POR QUILÔMETRO           | COMPARAÇÃO DOS ÍNDICES (média 63,7)   |
|  km   205  206  208  212  219  237   |  SAT-KM237  28,0 Crítico |####        |
|        A    A    A    N    N    C    |  SCA-KM208  60,3 Atenção |########    |
|  N Normal  A Atenção  C Crítico      |  CFTV-KM206 61,5 Atenção |########    |
|                                      |  PMV-KM205  64,3 Atenção |########    |
|                                      |  CBX-KM212  82,4 Normal  |##########  |
|                                      |  CFTV-KM219 85,6 Normal  |########### |
+--------------------------------------+---------------------------------------+
| TENDÊNCIA  CBX-KM212                 | FILA DE PRIORIDADE                    |
|  Queda de 0,107 V por semana         |  1. CFTV-KM206  Priorizar (inoperante)|
|  Alerta em cerca de 2 semanas        |  2. SCA-KM208   Priorizar             |
|                                      |  3. PMV-KM205   Programar             |
+--------------------------------------+---------------------------------------+
```

## 8. Papel da análise computacional e da Inteligência Artificial

A solução utiliza três níveis de análise.

**Regra e cálculo explícitos.** As notas do índice de saúde, os pesos, as faixas de classificação e a matriz de decisão foram definidos no projeto e são aplicados pelo computador sempre da mesma forma. Esse nível utiliza estruturas de dados, busca, ordenação, estruturas condicionais, repetições e funções. Sua principal vantagem é a rastreabilidade: toda recomendação pode ser explicada pelos dados e pela regra que a produziu.

**Aprendizado a partir dos dados.** Na regressão linear, os coeficientes da reta não são escolhidos por nós. Eles são estimados a partir do histórico de cada equipamento e atualizados a cada nova medição. É um modelo simples e transparente, que pode ser conferido manualmente, e é nesse sentido que a solução aprende com os dados.

**Etapas futuras.** Modelos mais complexos, como curvas de degradação não lineares, detecção automática de anomalias e aprendizado de máquina com várias variáveis, dependem de um histórico real de falhas, que não possuímos nesta etapa.

A solução proposta apoia a decisão de manutenção com indicadores e projeções. Ela não substitui o julgamento da equipe técnica nem afirma prever falhas com certeza.

## 9. Plano para a Sprint 2

### 9.1 Funcionalidades a desenvolver

1. Carga do cadastro e do histórico a partir de arquivos de dados simulados.
2. Validação dos registros e marcação da qualidade de cada dado.
3. Cálculo do índice de saúde e classificação da condição, com o motivo.
4. Cálculo do risco de falha e da tendência por regressão linear.
5. Aplicação da matriz de decisão e montagem da fila de prioridade.
6. Painel com as seis visualizações da seção 7.

### 9.2 Sequência de implementação

| Etapa | Entrega | Depende de |
|---|---|---|
| 1 | Modelo de dados e conjunto de dados simulados | Seções 3.2.1 e 3.2.4 |
| 2 | Leitura, validação e base única | Etapa 1 |
| 3 | Piora do indicador de cada equipamento, índice de saúde e classificação | Etapa 2 |
| 4 | Risco de falha e regressão linear sobre as séries semanais | Etapa 3 |
| 5 | Regras de priorização e fila | Etapas 3 e 4 |
| 6 | Painel | Etapas 3, 4 e 5 |
| 7 | Verificação com os exemplos deste documento | Todas |

A verificação utilizará os valores calculados neste documento como casos de teste. Os índices da seção 4.2, a fila da seção 6.5 e os coeficientes da seção 3.3.5 devem ser reproduzidos pelo programa.

### 9.3 Tecnologias escolhidas

| Tecnologia | Uso | Motivo |
|---|---|---|
| Python 3 | Toda a lógica do sistema | Linguagem estudada no curso |
| Biblioteca padrão do Python | Estruturas de dados, cálculos e leitura de arquivos | Mantém a solução simples e sem dependências para a lógica principal |
| Arquivos JSON | Base de dados simulada | Representam diretamente listas e dicionários |
| Matplotlib | Gráficos de tendência e de comparação | Produz os gráficos exigidos no painel |

## 10. Critérios adotados e limitações

**Critérios definidos no projeto.** Os pesos do índice de saúde e do risco de falha, as faixas de classificação, os prazos das ações, as perguntas de criticidade e os limites do sinal de tendência são escolhas de projeto. Eles foram definidos a partir das referências consultadas e testados nos equipamentos simulados, mas não foram calibrados com dados reais. A calibração depende do histórico de falhas da Motiva.

**Limites entre classes.** Dois equipamentos com índices muito próximos, como 74,9 e 75,0, recebem classes diferentes e, em alguns casos, ações diferentes. Esse efeito é próprio de qualquer classificação por faixas, e por isso o painel mostra sempre o índice ao lado da classe.

**Sobreposição entre índice de saúde e risco.** A tendência, a situação da manutenção preventiva e a vida útil entram no índice de saúde e também no risco de falha. Mantivemos essa sobreposição porque as duas grandezas respondem a perguntas diferentes, mas reconhecemos que esses três fatores acabam com peso maior no resultado final.

**Dados simulados.** Todos os equipamentos, leituras e resultados são simulados. Os valores foram escolhidos para serem coerentes com o funcionamento real dos equipamentos e para permitir o teste das regras.

**Exemplo regulatório.** Os limites de indisponibilidade utilizados vêm do contrato de uma rodovia federal operada por outra concessionária [5][6]. O cenário simulado é uma rodovia estadual da Motiva. Os limites foram usados por analogia, e os contratos reais do trecho não foram localizados. O Callbox não consta na tabela de limites desse contrato.

**Fontes consultadas em parte.** A norma ISO 13374 é paga, e apenas a amostra gratuita da Parte 2 foi consultada [35]. A norma ABNT NBR 5462 foi citada pela referência oficial.

**Informações de fabricantes.** As vantagens das soluções analisadas na seção 3.1.5 vêm da documentação dos próprios fabricantes. As limitações foram identificadas a partir da documentação pública.

**Alcance da solução.** O CMA proposto apoia a decisão. Ele não controla equipamentos, não substitui os sistemas de monitoramento existentes e não elimina a necessidade de inspeção em campo.

## 11. Referências

Todas as páginas foram acessadas em 2 dez. 2026.

1. NEOFEED. **A CCR agora é Motiva. Mas isso vai além de um rebranding**. Conteúdo apresentado por Motiva. 14 jul. 2025. Disponível em: https://neofeed.com.br/brand-stories/apresentado-por-motiva/a-ccr-agora-e-motiva-mas-isso-vai-alem-de-um-rebranding
2. MOTIVA. **Motiva Rodovias**. Disponível em: https://rodovias.motiva.com.br/
3. MOTIVA. **Sobre a SPVias**. Disponível em: https://rodovias.motiva.com.br/spvias/sobre/sobre-sp-vias/
4. MOTIVA SOROCABANA. **Motiva Sorocabana implanta novos painéis de mensagens variáveis em rodovias do interior paulista**. 29 abr. 2026. Disponível em: https://rodovias.motiva.com.br/sorocabana/noticias/2026/abril/motiva-sorocabana-implanta-novos-paineis-de-mensagens-variaveis-/
5. AGÊNCIA NACIONAL DE TRANSPORTES TERRESTRES (ANTT). **Programa de Exploração da Rodovia (PER)**: volume I: concessão rodoviária BR-040/GO/MG. Anexo do edital de concessão, versão publicada na página do projeto. Item 3.4.12, tabela 1. Brasília, DF: ANTT, [2024]. Disponível em: https://www.gov.br/antt/pt-br/assuntos/rodovias/novos-projetos-em-rodovias/br-040-go-mg-rota-dos-cristais/arquivos-para-download/edital-e-anexos/programa-de-exploracao-da-rodovia-volume-i
6. AGÊNCIA NACIONAL DE TRANSPORTES TERRESTRES (ANTT). **Via Cristais**. Lista de concessões. Disponível em: https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/via-cristais
7. AGÊNCIA NACIONAL DE TRANSPORTES TERRESTRES (ANTT). **Ofício Circular SEI nº 868/2026/SUROD/DIR-ANTT**: envio dos dados operacionais pelas concessionárias e utilização do SIR pela fiscalização. Brasília, DF: ANTT, 4 mar. 2026. Disponível em: https://www.gov.br/antt/pt-br/assuntos/rodovias/normativos-surod/oficios-circulares-orientativos/oficio-circular-no-868-2026-surod-dir-antt.pdf
8. AGÊNCIA NACIONAL DE TRANSPORTES TERRESTRES (ANTT). **Ofício Circular SEI nº 1191/2026/SUROD/DIR-ANTT**: orientações contratos dos verificadores. Brasília, DF: ANTT, 17 mar. 2026. Disponível em: https://www.gov.br/antt/pt-br/assuntos/rodovias/normativos-surod/oficios-circulares-orientativos/oficio-circular-no-1191-2026-surod-dir-antt.pdf
9. AGÊNCIA DE TRANSPORTE DO ESTADO DE SÃO PAULO (ARTESP). **ET-SUROD-GEFOR-C-SAU-CFTV-IVA**: inspeção de tráfego por meio de sistema de monitoração CFTV-IVA. Revisão 00. São Paulo: ARTESP, 2026. Disponível em: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/28321133-b4aa-4652-8749-b7dc63171969/download/et-surod-gefor-c-sau-cftv-iva.pdf
10. AGÊNCIA DE TRANSPORTE DO ESTADO DE SÃO PAULO (ARTESP). **ET-SUROD-GEFOR-C-OPE-RSC-SF**: requisitos do sistema de comunicação com o usuário via rede de dados sem fio. Revisão 00. São Paulo: ARTESP, 2026. Disponível em: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/de03f08f-a3f4-4363-bcef-7612c43a7b8b/download/et-surod-gefor-c-ope-rsc-sf.pdf
11. AGÊNCIA DE TRANSPORTE DO ESTADO DE SÃO PAULO (ARTESP). **ET-SUROD-GEFOR-FIS-EQP**: procedimentos de fiscalização da operacionalidade de equipamentos. Revisão 0. São Paulo: ARTESP, 2026. Disponível em: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/0f3170bf-d238-4180-9166-c71410993b75/download/et-surod-gefor-fis-eqp.pdf
12. AGÊNCIA DE TRANSPORTE DO ESTADO DE SÃO PAULO (ARTESP). **ET-SUROD-GEFOR-S-EQP-PMV**. Revisão 00. São Paulo: ARTESP, 2026. Disponível em: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/568bd409-e7aa-4092-83d8-03acd7c8bb90/download/et-surod-gefor-s-eqp-pmv.pdf
13. AGÊNCIA DE TRANSPORTE DO ESTADO DE SÃO PAULO (ARTESP). **ET-SUROD-GEFOR-S-OPR-EQP-04-SCA**. Revisão 0. São Paulo: ARTESP, 2026. Disponível em: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/be72cfca-5cff-4ba6-982a-65735e12fb67/download/et-surod-gefor-s-opr-eqp-04-sca.pdf
14. AGÊNCIA DE TRANSPORTE DO ESTADO DE SÃO PAULO (ARTESP). **ET-SUROD-GEFOR-S-OPE-EQP-CALLBOX**. Revisão 0. São Paulo: ARTESP, 2026. Disponível em: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/b59e842a-cf00-4446-8071-6ae626c5c721/download/et-surod-gefor-s-ope-eqp-callbox.pdf
15. ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **NBR 5462**: confiabilidade e mantenabilidade. Rio de Janeiro: ABNT, 1994.
16. ZHU, Tianwen et al. **A survey of predictive maintenance**: systems, purposes and approaches. arXiv:1912.07383v2, 22 mar. 2024. Disponível em: https://arxiv.org/abs/1912.07383
17. FEDERAL HIGHWAY ADMINISTRATION. **Guidelines for transportation management systems maintenance concept and plans**. Capítulo 2, capítulo 4 e apêndice B. Disponível em: https://ops.fhwa.dot.gov/docs/tmsmaintcptandplans/chapter2.htm e https://ops.fhwa.dot.gov/docs/tmsmaintcptandplans/chapter4.htm e https://ops.fhwa.dot.gov/docs/tmsmaintcptandplans/appendix-b.htm
18. FEDERAL HIGHWAY ADMINISTRATION. **Traffic detector handbook**: third edition: volume II. Chapter 6: sensor maintenance. FHWA-HRT-06-139. Disponível em: https://www.fhwa.dot.gov/publications/research/operations/its/06139/chapt6.cfm
19. FEDERAL HIGHWAY ADMINISTRATION. **iFlorida model deployment final evaluation report**. Seção 3: maintaining a network of field devices. Disponível em: https://ops.fhwa.dot.gov/publications/fhwahop08050/chap_3.htm
20. FEDERAL HIGHWAY ADMINISTRATION. **Applying transportation asset management to intelligent transportation systems assets**: a primer. FHWA-HOP-20-047. 2022. Disponível em: https://ops.fhwa.dot.gov/publications/fhwahop20047/chap5.htm
21. AASHTO, ITE e NEMA. **NTCIP 1203 v04.05**: object definitions for dynamic message signs. Rascunho para comentários. 12 set. 2024. Disponível em: https://ite.org/ITEORG/assets/File/NTCIP%201203v04-05_UCD.pdf
22. AASHTO, ITE e NEMA. **NTCIP 1204 v05.04**: environmental sensor station interface protocol. Rascunho para comentários. 10 out. 2024. Disponível em: https://ite.org/ITEORG/assets/File/NTCIP%201204v0504_UCD.pdf
23. DAKTRONICS. **Generic service VF-24XX Gen 4 display manual**. DD3875382. 2018. Disponível em: https://www.daktronics.com/web-documents/customer-service-manuals/dd3875382.pdf
24. AXIS COMMUNICATIONS. **AXIS Image Health Analytics**: user manual. Disponível em: https://help.axis.com/en-us/axis-image-health-analytics
25. VAISALA. **Present weather detector PWD22**: user's guide. M210543EN-B. 2004. Disponível em: https://gml.noaa.gov/aftp/data/aer/doc/manuals/PWD22_Manual.pdf
26. CAMPBELL SCIENTIFIC. **How often does the T107 or the ET107 need to be calibrated?** Disponível em: https://www.campbellsci.com.au/faqs?v=1725
27. KUMAR, M. e ERICKSON, C. **Case studies of maintaining ITS devices in rural areas**. Western Transportation Institute, 2006. Disponível em: https://westerntransportationinstitute.org/wp-content/uploads/2016/08/426349_ITS_Maint_Final_Report.pdf
28. IBM. **Default scores**. IBM Maximo Health. Disponível em: https://www.ibm.com/docs/en/mhmpmh-and-p-u/cd?topic=settings-default-scores
29. IBM. **IBM Maximo Application Suite pricing**. Disponível em: https://www.ibm.com/products/maximo/pricing
30. ZABBIX. **Zabbix manual**: features e SLA. Disponível em: https://www.zabbix.com/documentation/current/en/manual/introduction/features
31. SILVA, Tiago de Jesus e PEDROSO, Gabriel. **Caso de uso**: maior prontidão e eficiência nos serviços da CCR com Zabbix. Zabbix Conference LatAm 2023. Disponível em: https://assets.zabbix.com/events/2023/conference_latam_2023/slides/3-gabriel-tiago-conference-2023.pdf
32. KAMMER, Michael. **Highway monitoring with Zabbix and Nova Rota do Oeste**. Zabbix Blog, 1 abr. 2026. Disponível em: https://blog.zabbix.com/highway-monitoring-with-zabbix-and-nova-rota-oeste/32810/
33. FRACTTAL. **Mejores softwares para medir MTBF y MTTR**. 18 nov. 2026. Disponível em: https://www.fracttal.com/es/blog/software-mtbf-mttr-mantenimiento-industrial
34. NATIONAL AERONAUTICS AND SPACE ADMINISTRATION (NASA). **Reliability-centered maintenance guide for facilities and collateral equipment**. 2008. Disponível em: https://www.nasa.gov/wp-content/uploads/2023/06/nasa-rcmguide.pdf
35. INTERNATIONAL ORGANIZATION FOR STANDARDIZATION. **ISO 13374-2:2007**: condition monitoring and diagnostics of machines: data processing, communication and presentation: part 2: data processing. Amostra gratuita. Disponível em: https://cdn.standards.iteh.ai/samples/36645/a8422381958f4001b6b62df06e85092f/ISO-13374-2-2007.pdf
36. NAPPI, Roberto. **Integrated maintenance**: analysis and perspective of innovation in railway sector. arXiv:1404.7560, 2014. Disponível em: https://arxiv.org/abs/1404.7560
37. ARC-IT. **MCM field equipment maintenance**. Architecture Reference for Cooperative and Intelligent Transportation. Disponível em: https://www.arc-it.net/html/functionalobjects/funobj453.html
38. FEW, Stephen. **Why most dashboards fail**. Perceptual Edge, 2007. Disponível em: https://blogs.ischool.berkeley.edu/i247s13/files/2013/02/WhyMostDashboardsFail.pdf
39. W3C. **Understanding success criterion 1.4.1**: use of color. WCAG 2.2. Disponível em: https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html
40. UNIVERSIDADE FEDERAL DE PERNAMBUCO. Centro de Informática. **Modelo de regressão simples**. Disponível em: https://www.cin.ufpe.br/~rmcrs/ESAP/arquivos/RegressaoSimples.pdf
41. MORETTIN, Pedro A. **Regressão linear simples**. Aula 4 da disciplina MAE 5905. Instituto de Matemática e Estatística da Universidade de São Paulo, 2021. Disponível em: https://users.ime.usp.br/~pam/Aula4.pdf
42. PYTHON SOFTWARE FOUNDATION. **statistics**: mathematical statistics functions. Disponível em: https://docs.python.org/3/library/statistics.html
43. NATIONAL INSTITUTE OF STANDARDS AND TECHNOLOGY (NIST). **Linear least squares regression**. Seção 4.1.4.1. Disponível em: https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm
44. MATHWORKS. **RUL estimation using RUL estimator models**. Predictive Maintenance Toolbox. Disponível em: https://www.mathworks.com/help/predmaint/ug/rul-estimation-using-rul-estimator-models.html
45. BATTERY UNIVERSITY. **BU-501**: basics about discharging. 2021. Disponível em: https://batteryuniversity.com/article/bu-501-basics-about-discharging
46. PYTHON SOFTWARE FOUNDATION. **Time complexity of operations on built-in types** e **bisect**: array bisection algorithm. Disponível em: https://docs.python.org/3/builtins/time-complexity.html e https://docs.python.org/3/library/bisect.html
47. CORMEN, Thomas H. et al. **Algoritmos**: teoria e prática. 3. ed. Rio de Janeiro: Elsevier, 2012.
48. ARTESP. **Estações meteorológicas reforçam segurança nas rodovias concedidas do Estado**. ABC do ABC, 18 out. 2024. Disponível em: https://abcdoabc.com.br/estacoes-meteorologicas-reforcam-seguranca-nas-rodovias-concedidas-do-estado/
49. MEDEIROS, H. **Motiva e CART vão instalar mais de 80 torres celulares em rodovias**. Teletime, 6 nov. 2026. Disponível em: https://teletime.com.br/06/11/2026/cart-motiva-80-torres-rodovias/
