# Núcleos, Threads e Aplicação de Processadores

## Regra Fundamental

* **NUNCA escolha CPU apenas pela quantidade de núcleos.**
* **NUNCA use GHz isoladamente para comparar processadores de arquiteturas diferentes.**
* **SEMPRE considere IPC, frequência efetiva, cache, latência, número de núcleos e workload.**
* **SEMPRE diferencie desempenho single-thread de multi-thread.**

# Núcleo

* Unidade física de execução da CPU.
* Cada núcleo pode executar trabalho independente.
* Mais núcleos favorecem cargas paralelas quando o software escala.

# Thread

* Fluxo lógico de execução.
* SMT/Hyper-Threading pode permitir múltiplas threads por núcleo.
* **NUNCA tratar 8 cores/16 threads como equivalente a 16 cores físicos.**

# Single-Thread

* Importante para:
  * Jogos.
  * Interface.
  * Alguns compiladores.
  * Aplicações com thread principal forte.
* Depende de:
  * IPC.
  * Clock.
  * Cache.
  * Latência.
* **SEMPRE considerar desempenho por núcleo para FPS alto.**

# Multi-Thread

* Importante para:
  * Renderização.
  * Encode.
  * Compilação.
  * Simulação.
  * VMs.
* **SEMPRE verificar se o software realmente escala para muitos núcleos.**

# Lei de Amdahl

* Parte serial limita ganho total de paralelismo.
* **NUNCA assumir que dobrar núcleos dobra desempenho.**

# Gaming

## 60–120 FPS

* CPU intermediária moderna costuma ser suficiente.
* GPU normalmente recebe maior prioridade no orçamento.

## 144–240 FPS

* Desempenho por núcleo ganha importância.
* Cache e latência passam a ser críticos.

## 360 FPS+

* Fortemente dependente de CPU em e-sports.
* **SEMPRE priorizar CPU de excelente desempenho por núcleo.**

# 6 Cores / 12 Threads

* Bom ponto de entrada/intermediário para gaming.
* Pode atender:
  * Uso geral.
  * Jogos.
  * Produtividade leve.
* **NUNCA considerar automaticamente insuficiente só por ter 6 cores.**

# 8 Cores / 16 Threads

* Forte para:
  * Gaming.
  * Streaming.
  * Multitarefa.
* Pode oferecer maior longevidade em workloads paralelos.

# 12 Cores ou Mais

* Útil para:
  * Render.
  * Compilação pesada.
  * Workstation.
* Para gaming puro:
  * Pode oferecer retorno menor por real investido.
* **NUNCA sacrificar uma GPU muito melhor apenas para aumentar núcleos sem necessidade.**

# Arquitetura Híbrida Intel

* Algumas CPUs possuem:
  * Performance-cores.
  * Efficient-cores.
* Total de cores não representa núcleos idênticos.
* **SEMPRE considerar P-cores e E-cores separadamente quando relevante.**
* Scheduler e sistema operacional influenciam distribuição de carga.

# Cache

* Cache reduz acessos à RAM.
* Pode afetar fortemente gaming.
* CPUs X3D demonstram como cache elevado pode melhorar jogos.
* **NUNCA comparar CPU apenas por cores/threads.**

# Frequência

* Boost depende de:
  * Temperatura.
  * Potência.
  * Número de cores ativos.
* **NUNCA tratar frequência máxima anunciada como clock constante em todos os núcleos.**

# IPC

* Instructions Per Cycle depende da microarquitetura.
* **NUNCA comparar 4,5 GHz de duas arquiteturas como se fossem iguais.**

# Streaming

* Pode utilizar:
  * CPU.
  * Encoder dedicado da GPU.
* Se usar encoder da GPU:
  * Pressão sobre CPU pode diminuir.
* **SEMPRE perguntar ou inferir método de encoding quando isso alterar a recomendação.**

# Compilação

* Beneficia:
  * Muitos núcleos.
  * RAM.
  * SSD.
* Escala varia por projeto e ferramenta.

# Máquinas Virtuais

* Exigem:
  * Núcleos.
  * RAM.
* **SEMPRE reservar recursos para host e guests.**

# IA e Ciência de Dados

* CPU importa em:
  * Pré-processamento.
  * Data loading.
  * Inferência CPU.
* GPU pode dominar treinamento.
* **NUNCA superdimensionar CPU sem considerar o pipeline completo.**

# Gargalo

* CPU com muitos núcleos pode ainda limitar FPS por:
  * Baixo desempenho por núcleo.
  * Latência.
  * Cache.
* **NUNCA usar número total de threads para prever gargalo.**

# Perfis de Uso

| Uso | Prioridade de CPU |
|---|---|
| Gaming 60–120 Hz | **Single-thread + 6–8 cores bons** |
| Gaming 144–240 Hz | **Single-thread forte + baixa latência** |
| Gaming 360 Hz+ | **CPU high-end para jogos** |
| Streaming por GPU | **CPU intermediária/forte** |
| Streaming por CPU | **Mais cores ganham importância** |
| Render/encode | **Multi-core forte** |
| VMs | **Muitos cores + muita RAM** |
| Compilação pesada | **Multi-core + SSD/RAM** |

# Estados

## ADEQUADA

* CPU atende FPS/workload com margem.

## ADEQUADA COM RESTRIÇÕES

* Pode limitar em FPS alto ou cargas paralelas pesadas.

## SUPERDIMENSIONADA

* Muito dinheiro em CPU sem benefício proporcional.

## INSUFICIENTE

* Não sustenta workload ou FPS alvo.

# Regra de Orçamento Gamer

* **CPU = aproximadamente 15% a 20% do orçamento utilizável como referência.**
* **GPU = aproximadamente 40% a 50%.**
* **NUNCA aplique esta proporção cegamente a workstation.**

# Regra de Decisão para IA

* **1. Identifique uso principal.**
* **2. Identifique FPS alvo.**
* **3. Avalie single-thread.**
* **4. Avalie cores/threads.**
* **5. Avalie cache.**
* **6. Avalie consumo e refrigeração.**
* **7. Compare preço com GPU.**
* **8. Evite superdimensionamento.**
* **9. Classifique.**

# Formato Obrigatório

**CPU/aplicação: ADEQUADA — 6/12 com bom desempenho por núcleo atende o alvo informado sem consumir orçamento excessivo da GPU.**

ou

**CPU/aplicação: SUPERDIMENSIONADA — o processador oferece capacidade muito acima da necessidade do jogo e consome orçamento que poderia aumentar significativamente a GPU.**

# Regra Final

* **NUNCA use cores isoladamente.**
* **NUNCA use GHz isoladamente.**
* **SEMPRE considerar workload, IPC, cache e FPS alvo.**
