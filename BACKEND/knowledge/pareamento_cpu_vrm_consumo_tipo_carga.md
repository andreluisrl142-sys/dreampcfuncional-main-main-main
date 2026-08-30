# Pareamento de CPU com VRM por Consumo e Tipo de Carga

## Regra Fundamental

* **SEMPRE faça o pareamento pelo consumo real esperado e pelo workload.**
* **NUNCA utilize apenas os rótulos Ryzen 5, Ryzen 7, Core i5 ou Core i7.**
* **NUNCA utilize apenas TDP/PBP.**
* **SEMPRE considere turbo, boost e limites configurados pela placa-mãe.**

# Classes de Carga da CPU

## C1 — Baixa

* Até aproximadamente **90 W sustentados**.
* VRM básico de boa qualidade pode ser suficiente.

## C2 — Moderada

* Aproximadamente **90–140 W sustentados**.
* Preferir:
  * Dissipador de VRM.
  * Airflow real.

## C3 — Alta

* Aproximadamente **140–200 W sustentados**.
* Preferir:
  * VRM intermediário/forte.
  * Dissipadores robustos.
  * Gabinete ventilado.

## C4 — Muito Alta

* Acima de aproximadamente **200 W sustentados**.
* Exigir:
  * VRM forte.
  * Dissipação robusta.
  * Testes confiáveis.
  * Airflow adequado.

# Intel

## PBP

* Processor Base Power.
* **NÃO representa sozinho o consumo turbo máximo.**

## MTP

* Maximum Turbo Power.
* Deve ser considerado no pareamento.

## Exemplo: Core i5-14400F

* PBP: **65 W**.
* MTP: **148 W**.
* O processador pode entrar na faixa **C3** em carga turbo elevada.

## Pareamento com H610 Básica

* Gaming:
  * Pode ser aceitável.
  * **Exigir airflow e BIOS compatível.**
* All-core prolongado:
  * **VALIDAÇÃO NECESSÁRIA / NÃO PREFERENCIAL.**

## Pareamento com B760 Dissipada

* Maior margem térmica.
* Preferível quando:
  * Render.
  * Encode.
  * Compilação.
  * CPU ficará em carga contínua.

# AMD

## TDP

* Não deve ser usado como consumo elétrico exato.

## PPT

* Mais útil para estimar limite de potência do pacote.
* PBO pode aumentar a demanda.

## Regra

* Ryzen 9 não deve ser pareado com A520/A620 básica apenas porque existe suporte de BIOS.
* Ryzen 5 normalmente é mais fácil de sustentar.
* Ryzen 7 varia fortemente conforme modelo.
* **SEMPRE avaliar CPU específica.**

# Gaming vs Produtividade

## Gaming

* A carga varia.
* Muitas vezes é inferior à carga all-core contínua.
* CPU forte pode funcionar adequadamente em placa intermediária.

## Render / Encode / Compilação / Simulação

* Podem manter alta potência durante longos períodos.
* **AUMENTE a exigência térmica da placa quando o workload for contínuo.**

# Matriz de Pareamento

| Classe da CPU | VRM Básico | VRM Intermediário | VRM Forte |
|---|---|---|---|
| **C1** | **ADEQUADO** | **ADEQUADO** | **ADEQUADO** |
| **C2** | **AIRFLOW/LIMITES** | **ADEQUADO** | **ADEQUADO** |
| **C3** | **NÃO PREFERENCIAL** | **AIRFLOW/VALIDAR** | **ADEQUADO** |
| **C4** | **NÃO RECOMENDADO** | **VALIDAÇÃO NECESSÁRIA** | **ADEQUADO/VALIDAR TESTES** |

# Fator Gabinete

## Mesh Bem Ventilado

* Aumenta margem térmica do VRM.

## Frente Restritiva

* Pode elevar temperatura interna.
* **SEMPRE reduzir confiança térmica quando o airflow for ruim.**

# Fator Cooler

## Air Cooler

* Pode fornecer fluxo indireto sobre VRM.

## Top-Down

* Pode ajudar diretamente o VRM.

## AIO

* Pode reduzir fluxo local.
* **SEMPRE compensar com fans de gabinete.**

# Fator Ambiente

* Temperatura ambiente alta reduz margem.
* **SEMPRE considerar ambiente quando o usuário relata superaquecimento.**

# Power Limits

## Limite Conservador

* Pode transformar um pareamento marginal em configuração funcional.
* Deve ser explicitado ao usuário.

## Limite Liberado

* Aumenta demanda do VRM.
* **NUNCA liberar potência em placa básica sem validação.**

# Overclock

* Aumenta consumo e corrente.
* **SEMPRE subir uma categoria de exigência de VRM quando houver overclock relevante.**

# Undervolt

* Pode reduzir carga.
* Deve ser validado por estabilidade.
* **NUNCA presumir undervolt estável.**

# Upgrade Futuro

* Se o usuário pretende instalar CPU de maior consumo:
  * **PREFIRA placa uma classe acima do mínimo atual.**
* **NUNCA recomende placa excessivamente cara apenas por "future proof".**

# Orçamento Gamer

* Em gaming, GPU normalmente recebe maior prioridade.
* **NUNCA sacrifique uma categoria inteira de GPU apenas para comprar placa-mãe high-end sem necessidade.**
* Mas:
  * **NUNCA economize ao ponto de o VRM limitar a CPU escolhida.**

# Estados

## PAREAMENTO IDEAL

* VRM possui margem adequada.

## PAREAMENTO ACEITÁVEL

* Funciona com airflow normal.

## PAREAMENTO CONDICIONAL

* Exige airflow, power limit ou validação.

## NÃO RECOMENDADO

* VRM tende a operar sem margem para a carga pretendida.

# Regra de Decisão para IA

* **1. Identifique CPU exata.**
* **2. Determine consumo máximo e sustentado esperado.**
* **3. Identifique workload.**
* **4. Classifique CPU em C1/C2/C3/C4.**
* **5. Identifique classe do VRM.**
* **6. Considere dissipador.**
* **7. Considere airflow.**
* **8. Considere BIOS/power limits.**
* **9. Considere overclock/PBO.**
* **10. Classifique o pareamento.**

# Formato Obrigatório

**CPU/VRM: PAREAMENTO CONDICIONAL — a CPU pode atingir aproximadamente 148 W em turbo, enquanto a placa utiliza projeto térmico de entrada. Para gaming, utilizar airflow adequado; para carga all-core contínua, preferir B760 com dissipação de VRM mais robusta.**

# Regra Final

* **SEMPRE olhar potência real.**
* **SEMPRE olhar duração da carga.**
* **SEMPRE olhar dissipação do VRM.**
* **NUNCA usar apenas socket, chipset ou TDP.**
