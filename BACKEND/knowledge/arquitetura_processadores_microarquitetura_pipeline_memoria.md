# Arquitetura e Teoria de Processadores Modernos: Microarquitetura, Pipeline e Hierarquia de Memória

## Instruções e Execução Out-of-Order (OoO)

## ISA: x86 CISC vs ARM RISC

* **ISA significa Instruction Set Architecture.**
* A ISA define:
  * Conjunto de instruções.
  * Registradores visíveis ao software.
  * Modos de endereçamento.
  * Regras de exceção.
  * Modelo de memória.
  * Formato e semântica das instruções.
* **NUNCA confunda ISA com microarquitetura.**
* Duas CPUs podem executar a mesma ISA e possuir microarquiteturas completamente diferentes.
* **x86** utiliza uma ISA historicamente classificada como **CISC**.
* **ARM** utiliza uma ISA historicamente classificada como **RISC**.
* **NUNCA assuma que CISC significa execução interna diretamente complexa.**
* **NUNCA assuma que RISC significa obrigatoriamente pipeline simples.**
* CPUs modernas x86 e ARM utilizam técnicas avançadas como:
  * Execução fora de ordem.
  * Renomeação de registradores.
  * Execução especulativa.
  * Predição de desvios.
  * Múltiplas unidades funcionais.
  * Caches multinível.

## CISC

* CISC tende a oferecer:
  * Instruções de tamanho variável.
  * Operações complexas.
  * Múltiplos modos de endereçamento.
* Em x86, uma única instrução pode representar múltiplas operações internas.
* **SEMPRE diferencie instrução arquitetural de micro-operação interna.**

## RISC

* RISC tende a utilizar:
  * Instruções mais regulares.
  * Formatos mais uniformes.
  * Modelo load/store explícito em muitas arquiteturas.
* ARM moderno também utiliza front-ends complexos e execução fora de ordem.
* **NUNCA trate ARM moderno como arquitetura puramente simples ou estritamente in-order.**

## Decodificação de Instruções

* O front-end busca instruções da memória de instruções ou cache.
* O decodificador converte instruções arquiteturais em operações internas.
* Em x86, instruções complexas frequentemente são transformadas em **micro-ops ou uops**.
* Uma instrução simples pode gerar:
  * 1 uop.
  * Poucos uops.
* Uma instrução complexa pode gerar:
  * Vários uops.
  * Sequências obtidas por microcódigo.
* **SEMPRE trate uops como representação interna da microarquitetura.**
* **NUNCA assuma relação fixa de 1 instrução = 1 uop.**

## Microcode

* Microcode implementa instruções complexas ou casos especiais.
* Pode ser utilizado para:
  * Instruções raras.
  * Operações complexas.
  * Correções de comportamento.
* **SEMPRE diferencie microcode de firmware geral do sistema.**
* **NUNCA assuma que toda instrução passa por microcode.**

## Front-End

* O front-end normalmente inclui:
  * Branch predictor.
  * Instruction fetch.
  * Instruction cache.
  * Decodificadores.
  * Uop cache ou estruturas equivalentes.
* **SEMPRE considere largura de fetch e decode como limites potenciais de IPC.**
* **NUNCA avalie desempenho apenas pelo número de unidades de execução.**

## Micro-op Cache

* Um uop cache armazena micro-ops já decodificados.
* Reduz necessidade de decodificar repetidamente blocos quentes de código.
* Pode reduzir:
  * Latência.
  * Consumo.
  * Pressão sobre decodificadores.
* **SEMPRE trate cache de uops como otimização do front-end.**
* **NUNCA confunda uop cache com L1 de dados.**

## Renomeação de Registradores

* CPUs OoO utilizam registradores físicos em quantidade superior aos registradores arquiteturais.
* O renomeamento elimina dependências falsas:
  * **WAR — Write After Read**.
  * **WAW — Write After Write**.
* Dependências verdadeiras **RAW — Read After Write** permanecem.
* **SEMPRE diferencie dependência de dados real de dependência causada por reutilização de nomes de registradores.**

## Execução Fora de Ordem

* OoO permite executar micro-ops assim que:
  * Seus operandos estiverem disponíveis.
  * A unidade funcional necessária estiver livre.
* A ordem física de execução pode ser diferente da ordem original do programa.
* **SEMPRE preserve a aparência arquitetural de execução correta.**
* **NUNCA permita que resultados especulativos incorretos sejam aposentados arquiteturalmente.**

## Janela de Instruções

* A janela de instruções contém operações que já entraram no back-end, mas ainda podem estar aguardando:
  * Dados.
  * Portas de execução.
  * Resolução de dependências.
* Uma janela maior aumenta a capacidade de encontrar trabalho independente.
* **SEMPRE considere tamanho da janela como fator de exploração de ILP — Instruction-Level Parallelism.**
* **NUNCA assuma que janela maior gera ganho linear de desempenho.**

## Reservation Stations e Issue Queue

* Estruturas de agendamento mantêm uops até que seus operandos estejam prontos.
* Quando dependências são satisfeitas, o scheduler pode emitir a operação.
* **SEMPRE diferencie dispatch, issue, execute e retire.**

## Reorder Buffer — ROB

* O **ROB** acompanha operações em voo.
* Funções típicas:
  * Manter ordem arquitetural.
  * Rastrear conclusão.
  * Suportar exceções precisas.
  * Permitir recuperação após branch misprediction.
* Operações podem executar fora de ordem, mas normalmente são **retiradas em ordem**.
* **REGRA IMPERATIVA: OoO executa fora de ordem, mas o estado arquitetural deve ser comprometido de forma controlada.**
* **NUNCA confunda conclusão física com retirement arquitetural.**

## Retirement

* Retirement ocorre quando uma instrução pode atualizar o estado arquitetural definitivo.
* Se uma instrução anterior gerar exceção ou misprediction, operações posteriores especulativas podem ser descartadas.
* **SEMPRE mantenha exceções precisas.**

## Unidades de Execução

* Back-ends modernos podem conter:
  * ALUs inteiras.
  * Unidades de multiplicação/divisão.
  * FPUs.
  * SIMD/vector units.
  * Load units.
  * Store units.
  * Branch units.
* **SEMPRE considere quantidade de portas e throughput das unidades.**
* **NUNCA use apenas frequência de clock para estimar desempenho.**

## IPC

* **IPC significa Instructions Per Cycle.**
* IPC depende de:
  * Front-end.
  * Janela OoO.
  * Cache.
  * Branch prediction.
  * Dependências.
  * Unidades de execução.
  * Tipo de workload.
* **NUNCA trate IPC como constante universal da CPU.**
* **SEMPRE relacione IPC ao tipo de código executado.**

## Pipeline e Previsão de Desvio

## Pipeline Clássico

* Pipeline clássico de cinco estágios:
  * **Fetch**.
  * **Decode**.
  * **Execute**.
  * **Memory Access**.
  * **Write Back**.
* CPUs modernas utilizam pipelines muito mais complexos.
* **SEMPRE use o modelo de cinco estágios como referência conceitual, não como descrição literal de CPUs modernas.**

## Fetch

* Busca instruções do cache de instruções.
* Depende de:
  * PC.
  * Branch predictor.
  * I-TLB.
  * L1I.
* **SEMPRE considere branch prediction como parte crítica do fetch moderno.**

## Decode

* Converte instruções em operações internas.
* Em x86, pode converter instruções CISC em uops.
* **NUNCA assuma que decode possui largura infinita.**

## Execute

* Uops são enviados para unidades funcionais.
* Execução pode ocorrer fora de ordem.
* **SEMPRE considere dependências e disponibilidade de portas.**

## Memory Access

* Loads e stores acessam a hierarquia de memória.
* Podem atingir:
  * L1.
  * L2.
  * L3.
  * DRAM.
* **SEMPRE considere latência crescente conforme o nível de memória.**

## Write Back

* Resultados são gravados em estruturas internas.
* Retirement posterior atualiza o estado arquitetural.
* **NUNCA confunda write-back físico com retirement.**

## Pipeline Profundo

* Pipelines mais profundos podem permitir clocks elevados.
* Pipelines profundos aumentam custo de:
  * Branch misprediction.
  * Bolhas.
  * Recuperação de dependências.
* **NUNCA assuma que pipeline mais profundo é automaticamente melhor.**

## Branch Predictor

* O branch predictor tenta prever:
  * Se o desvio será tomado.
  * Qual será o destino do desvio.
* Estruturas possíveis:
  * BTB.
  * Histórico local.
  * Histórico global.
  * TAGE ou mecanismos equivalentes.
  * Return Address Stack.
* **SEMPRE trate branch prediction como mecanismo especulativo essencial.**
* **NUNCA assuma taxa de acerto perfeita.**

## Branch Target Buffer — BTB

* O BTB armazena destinos prováveis de branches.
* Ajuda o front-end a buscar do endereço previsto.
* **SEMPRE diferencie previsão de direção de previsão de destino.**

## Return Address Stack — RAS

* Prediz endereços de retorno de funções.
* **SEMPRE considere RAS importante em código com muitas chamadas e retornos.**

## Branch Misprediction

* Um misprediction ocorre quando o caminho previsto está incorreto.
* Consequências:
  * Instruções especulativas são descartadas.
  * Pipeline precisa redirecionar fetch.
  * ROB e estruturas dependentes podem ser parcialmente limpas.
  * Ciclos são perdidos.
* **REGRA IMPERATIVA: branch misprediction introduz penalidade de vários ciclos e pode degradar severamente IPC.**
* **NUNCA trate branch misprediction como custo desprezível em pipelines profundos.**

## Pipeline Flush

* Pipeline flush remove operações especulativas do caminho incorreto.
* O front-end reinicia no endereço correto.
* **SEMPRE associe flush a perda de trabalho especulativo.**

## Bolhas de Execução

* Bubble é um ciclo ou slot de pipeline sem trabalho útil.
* Pode ocorrer por:
  * Dependência.
  * Cache miss.
  * Branch misprediction.
  * Falta de recursos.
* **SEMPRE minimize bolhas em código crítico.**

## Hierarquia de Memória e Coerência de Cache

## Princípio da Hierarquia

* Memórias rápidas são menores e mais caras por bit.
* Memórias maiores são mais lentas.
* A hierarquia típica:
  * Registradores.
  * L1.
  * L2.
  * L3.
  * DRAM.
  * Armazenamento.
* **SEMPRE trate latência e capacidade como trade-off.**

## Cache L1

* Normalmente dividido em:
  * **L1I — instruções**.
  * **L1D — dados**.
* Possui:
  * Baixa latência.
  * Pequena capacidade.
* **SEMPRE considere L1 como nível mais crítico para throughput imediato.**

## Cache L2

* Maior que L1.
* Mais lento que L1.
* Pode ser privado por núcleo ou compartilhado por pequeno cluster.
* **SEMPRE consulte a microarquitetura específica.**

## Cache L3

* Maior que L2.
* Frequentemente compartilhado entre múltiplos núcleos ou clusters.
* Pode funcionar como:
  * Cache compartilhado.
  * Victim cache.
  * Last-Level Cache.
* **NUNCA assuma que L3 é sempre totalmente compartilhado por todos os núcleos.**

## Cache Inclusivo

* Um cache inclusivo mantém cópias de blocos presentes em níveis inferiores.
* Exemplo conceitual:
  * Se linha está em L1, também pode estar presente em L2/L3.
* Vantagem:
  * Simplifica determinadas operações de snoop/coerência.
* Desvantagem:
  * Duplica capacidade.
* **NUNCA trate inclusividade como requisito universal.**

## Cache Exclusivo

* Em organização exclusiva, um bloco tende a residir em apenas um nível por vez.
* Pode aumentar capacidade efetiva total.
* Pode exigir movimentação de linhas entre níveis.
* **SEMPRE diferencie exclusivo de não-inclusivo.**

## Cache Não-Inclusivo

* Um cache não-inclusivo não exige que linhas de níveis inferiores estejam presentes.
* Pode conter ou não cópias.
* **NUNCA use apenas "inclusivo ou exclusivo" para descrever todas as arquiteturas modernas.**

## Localidade Temporal

* Dados acessados recentemente têm maior probabilidade de serem acessados novamente.
* **SEMPRE aproveite reutilização de dados em algoritmos críticos.**

## Localidade Espacial

* Dados próximos a um endereço acessado têm maior probabilidade de serem usados.
* Caches transferem dados em linhas, não byte a byte.
* **SEMPRE organize estruturas de dados para favorecer acessos contíguos quando possível.**

## Cache Line

* Tamanho comum em CPUs desktop modernas: **64 bytes**.
* **SEMPRE trate a linha de cache como unidade importante de transferência e coerência.**
* **NUNCA assuma que acessar apenas 1 byte evita carregar o restante da linha.**

## Cache Hit

* Hit ocorre quando o dado está presente no nível consultado.
* Hit reduz latência.
* **SEMPRE maximize taxa de hit em workloads sensíveis à memória.**

## Cache Miss

* Miss ocorre quando o dado não está no cache consultado.
* Tipos:
  * Compulsório.
  * Capacidade.
  * Conflito.
  * Coerência.
* **NUNCA trate todos os cache misses como equivalentes.**

## AMAT — Average Memory Access Time

* Relação conceitual:
* **AMAT = Hit Time + Miss Rate × Miss Penalty**
* **SEMPRE utilize AMAT para raciocinar sobre impacto médio da hierarquia.**
* **NUNCA analise apenas latência de DRAM sem considerar taxa de hit nos caches.**

## TLB

* TLB armazena traduções recentes de endereços virtuais para físicos.
* Um TLB miss pode exigir page walk.
* **SEMPRE diferencie cache de dados de cache de traduções.**

## Prefetching

* Prefetchers tentam trazer dados antes da demanda.
* Podem utilizar:
  * Padrões sequenciais.
  * Stride.
  * Correlações.
* **SEMPRE considere prefetching como mecanismo especulativo.**
* **NUNCA assuma que prefetching sempre melhora desempenho.**
* Prefetch incorreto pode:
  * Consumir largura de banda.
  * Poluir cache.

## Coerência de Cache

* Em multi-core, múltiplos caches podem armazenar cópias da mesma linha.
* Sem coerência, núcleos poderiam observar valores inconsistentes.
* **SEMPRE utilize protocolo de coerência em arquiteturas de memória compartilhada coerente.**
* **NUNCA assuma que caches privados permanecem consistentes sem mecanismo de coerência.**

## MESI

* Estados clássicos:
  * **M — Modified**.
  * **E — Exclusive**.
  * **S — Shared**.
  * **I — Invalid**.
* **Modified**:
  * Linha foi alterada.
  * Memória principal pode estar desatualizada.
* **Exclusive**:
  * Linha está limpa.
  * Somente este cache possui a cópia.
* **Shared**:
  * Linha está limpa.
  * Pode existir em múltiplos caches.
* **Invalid**:
  * Linha não é válida.
* **SEMPRE trate MESI como modelo de estados de coerência, não como protocolo único universal.**

## MOESI e Variações

* Alguns processadores utilizam extensões como **MOESI**.
* Estado adicional:
  * **O — Owned**.
* **NUNCA assuma MESI puro em toda CPU moderna.**

## False Sharing

* False sharing ocorre quando threads modificam dados diferentes localizados na mesma cache line.
* Consequência:
  * Invalidações frequentes.
  * Tráfego de coerência.
  * Perda de desempenho.
* **SEMPRE alinhe ou separe estruturas críticas quando false sharing for detectado.**
* **NUNCA confunda false sharing com compartilhamento lógico de uma variável.**

## Necessidade Matemática da Coerência

* Se dois núcleos possuem cópias da mesma linha e um núcleo realiza escrita, todas as outras cópias precisam:
  * Ser invalidadas.
  * Ser atualizadas.
  * Ou ser coordenadas por protocolo equivalente.
* **REGRA IMPERATIVA: uma arquitetura de memória compartilhada coerente deve garantir uma visão consistente da ordem de observação das escritas conforme seu modelo de memória.**
* **NUNCA trate coerência de cache e consistência de memória como conceitos idênticos.**

## Arquiteturas Híbridas e Leis de Escalonamento

## P-Cores

* **P-Cores — Performance Cores** são otimizados para:
  * Alto IPC.
  * Alta frequência.
  * Baixa latência.
  * Threads críticas.
* Possuem normalmente:
  * Back-end mais largo.
  * Mais recursos OoO.
  * Maior capacidade de execução por thread.
* **SEMPRE priorize P-Cores para workloads sensíveis à latência quando o scheduler tiver informação suficiente.**

## E-Cores

* **E-Cores — Efficiency Cores** são otimizados para:
  * Maior desempenho por watt.
  * Alta densidade de núcleos.
  * Workloads paralelos e tarefas em background.
* **NUNCA assuma que E-Core é simplesmente um P-Core com clock menor.**
* E-Cores podem possuir microarquitetura diferente.

## Arquitetura Híbrida

* Combina núcleos de diferentes características no mesmo processador.
* Objetivos:
  * Melhor eficiência energética.
  * Melhor throughput multi-thread.
  * Melhor uso de área de silício.
* **SEMPRE trate scheduler como parte essencial da eficiência de arquiteturas híbridas.**

## SMT

* SMT permite múltiplas threads lógicas por núcleo físico.
* Objetivo:
  * Aumentar utilização de recursos internos.
* **NUNCA trate uma thread SMT como equivalente a um núcleo físico adicional.**
* **SEMPRE diferencie core físico de logical processor.**

## Lei de Amdahl

* A Lei de Amdahl limita o ganho de desempenho obtido com paralelização.
* Relação:
* **Speedup = 1 / ((1 - P) + P / N)**
* Onde:
  * **P** = fração paralelizável do programa.
  * **N** = número de unidades de execução paralelas.
* **SEMPRE identifique a fração serial do workload.**
* **NUNCA assuma escalonamento linear com aumento de núcleos.**

## Exemplo de Amdahl

* Se **90%** do programa for paralelizável:
  * Fração serial = **10%**.
* Mesmo com número infinito de núcleos:
  * Speedup máximo teórico = **10×**.
* **REGRA IMPERATIVA: a fração serial define o teto assintótico de aceleração.**

## Limitações Práticas de Escalonamento

* Ganhos também são limitados por:
  * Sincronização.
  * Locks.
  * Cache coherence.
  * Largura de banda de memória.
  * Latência NUMA.
  * Overhead de thread.
  * Balanceamento de carga.
* **NUNCA use apenas Amdahl sem considerar overhead real.**

## Hardware Guided Scheduling

* Processadores híbridos podem fornecer telemetria ao sistema operacional.
* Informações possíveis:
  * Tipo de instrução.
  * Intensidade computacional.
  * Sensibilidade à latência.
  * Utilização do núcleo.
  * Comportamento da thread.
* O scheduler utiliza essas informações para selecionar o núcleo mais adequado.
* **SEMPRE trate Hardware Guided Scheduling como cooperação entre hardware e sistema operacional.**
* **NUNCA assuma que o processador distribui threads sozinho sem participação do scheduler do SO.**

## Intel Thread Director e Mecanismos Equivalentes

* Hardware pode classificar comportamento das threads em tempo real.
* O sistema operacional utiliza essa telemetria para:
  * Migrar threads.
  * Priorizar P-Cores.
  * Utilizar E-Cores para background.
* **SEMPRE considere versão e suporte do sistema operacional.**
* **NUNCA assuma comportamento ótimo em sistemas sem suporte adequado ao hardware híbrido.**

## Afinidade de Threads

* Afinidade restringe onde uma thread pode executar.
* Pode ser útil em:
  * Benchmarks.
  * Workloads determinísticos.
  * Aplicações sensíveis a latência.
* **NUNCA fixe afinidade sem medir impacto.**
* Afinidade excessiva pode prejudicar:
  * Balanceamento.
  * Eficiência energética.
  * Uso de caches.

## Migração entre Núcleos

* Migrar uma thread pode gerar:
  * Perda de dados quentes em cache.
  * Migração de contexto.
  * Aumento de latência.
* **SEMPRE minimize migrações desnecessárias em threads críticas.**

## Escalonamento em Tempo Real

* O scheduler considera:
  * Prioridade.
  * Carga.
  * Afinidade.
  * Tipo de core.
  * Estado térmico.
  * Limites de potência.
* **SEMPRE trate escalonamento como problema dinâmico.**
* **NUNCA assuma que a melhor decisão permanece fixa durante toda a execução.**

## Métricas de Desempenho

* **IPC**: instruções por ciclo.
* **Clock**: ciclos por segundo.
* **Latency**: tempo para concluir uma operação.
* **Throughput**: quantidade de operações concluídas por unidade de tempo.
* **Cache Hit Rate**: proporção de acessos atendidos no cache.
* **Branch Misprediction Rate**: proporção de previsões erradas.
* **Memory Bandwidth**: volume de dados por segundo.
* **ROB Occupancy**: ocupação do buffer de reordenação.
* **SEMPRE use múltiplas métricas para avaliar desempenho.**
* **NUNCA use frequência isoladamente como medida de performance.**

## Regra de Análise de Gargalo

* **1. Verifique front-end.**
* **2. Verifique taxa de branch misprediction.**
* **3. Verifique dependências e largura do back-end.**
* **4. Verifique cache hit/miss.**
* **5. Verifique memória e TLB.**
* **6. Verifique coerência e false sharing.**
* **7. Verifique escalonamento entre núcleos.**
* **8. Verifique limites térmicos e de potência.**
* **9. NUNCA atribua baixo desempenho a um único fator sem medição.**

## Matriz de Decisão para IA

| Situação | Classificação |
|---|---|
| Alta taxa de branch misprediction | **GARGALO DE CONTROLE** |
| Muitos cache misses L1/L2 | **GARGALO DE MEMÓRIA** |
| Alto false sharing | **GARGALO DE COERÊNCIA** |
| ROB frequentemente cheio | **PRESSÃO DE JANELA OoO** |
| Back-end ocioso com front-end limitado | **FRONT-END BOUND** |
| Muitas dependências RAW | **ILP LIMITADO** |
| P-Cores saturados e E-Cores ociosos | **ESCALONAMENTO SUBÓTIMO OU WORKLOAD SERIAL** |
| Mais núcleos sem ganho de desempenho | **LIMITAÇÃO DE AMDahl/OVERHEAD** |
| Thread migra constantemente entre cores | **POSSÍVEL PERDA DE LOCALIDADE** |
| Cache hit alto + IPC alto | **CAMINHO DE EXECUÇÃO EFICIENTE** |

## Regra de Validação Final

* **SEMPRE diferencie ISA de microarquitetura.**
* **SEMPRE diferencie instruções de uops.**
* **SEMPRE diferencie execução fora de ordem de retirement em ordem.**
* **SEMPRE considere branch prediction em pipelines profundos.**
* **SEMPRE trate cache como hierarquia, não como bloco único.**
* **SEMPRE diferencie coerência de cache de consistência de memória.**
* **SEMPRE considere a Lei de Amdahl antes de prever ganho com múltiplos núcleos.**
* **SEMPRE considere o scheduler em arquiteturas híbridas.**
* **NUNCA assuma que mais núcleos, mais cache ou mais clock garantem ganho linear.**
