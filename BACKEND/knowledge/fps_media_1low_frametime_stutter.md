# FPS Médio, 1% Low, 0.1% Low, Frametime e Stutter

## Regra Fundamental

* **NUNCA avalie desempenho de jogos apenas pelo FPS médio.**
* **SEMPRE considere consistência de frametime.**
* **SEMPRE diferencie FPS médio, 1% low e 0.1% low.**
* **NUNCA trate dois PCs com a mesma média de FPS como equivalentes sem analisar lows e frametime.**

# FPS

* FPS significa Frames Per Second.
* Indica quantos quadros são produzidos por segundo.
* Quanto maior o FPS, menor tende a ser o tempo médio entre frames.

## Relação FPS × Frametime

**Frametime em ms = 1000 / FPS**

| FPS | Frametime aproximado |
|---:|---:|
| 30 | **33,33 ms** |
| 60 | **16,67 ms** |
| 75 | **13,33 ms** |
| 100 | **10,00 ms** |
| 120 | **8,33 ms** |
| 144 | **6,94 ms** |
| 165 | **6,06 ms** |
| 240 | **4,17 ms** |
| 360 | **2,78 ms** |

# FPS Médio

* Representa a média de quadros durante o período medido.
* Pode esconder quedas momentâneas.
* **NUNCA use FPS médio isoladamente para classificar fluidez.**

## Exemplo

* PC A:
  * Média: 120 FPS.
  * 1% low: 100 FPS.
* PC B:
  * Média: 120 FPS.
  * 1% low: 55 FPS.

* Os dois possuem a mesma média.
* O PC A tende a apresentar experiência mais consistente.

# 1% Low

* Representa uma medida dos frames mais lentos dentro da parte inferior da distribuição.
* É útil para avaliar estabilidade.
* **SEMPRE considere 1% low em comparação de gaming.**
* **NUNCA interprete 1% low como "FPS mínimo absoluto".**

# 0.1% Low

* Observa eventos ainda mais raros e lentos.
* Pode revelar:
  * Stutter.
  * Compilação de shaders.
  * Streaming de assets.
  * Processos em segundo plano.
* É mais sensível a ruído de medição.
* **NUNCA use uma única execução para conclusões fortes de 0.1% low.**

# Frametime

* Mede o tempo necessário para produzir cada frame.
* Uma linha de frametime uniforme tende a indicar maior fluidez.

## Exemplo

* 60 FPS estáveis:
  * Aproximadamente 16,67 ms por frame.
* Se um frame demora 70 ms:
  * O usuário pode perceber uma travada mesmo que a média permaneça alta.

# Stutter

* É uma interrupção perceptível na fluidez.
* Pode ocorrer por:
  * CPU.
  * GPU.
  * RAM.
  * VRAM.
  * SSD.
  * Shader compilation.
  * Drivers.
  * Sistema operacional.
  * Processos em background.
  * Engine do jogo.

* **NUNCA atribua todo stutter automaticamente à GPU.**
* **NUNCA atribua todo stutter automaticamente à falta de RAM.**

# Shader Compilation Stutter

* Pode ocorrer quando shaders são compilados durante gameplay.
* Pode acontecer mesmo em hardware forte.
* **NUNCA classifique automaticamente como gargalo permanente de hardware.**

# Traversal Stutter

* Pode ocorrer durante carregamento de novas áreas/assets.
* Pode estar relacionado ao engine, armazenamento ou streaming de dados.

# FPS Mínimo

* O menor FPS absoluto pode ser afetado por evento único.
* **NUNCA use mínimo absoluto isoladamente como principal métrica.**

# Mediana

* Pode ajudar a entender o centro da distribuição.
* Menos sensível a outliers que média.

# Percentis

* Percentis ajudam a observar consistência.
* **PREFIRA combinação de média + 1% low + frametime.**

# Relação com Refresh Rate

* FPS e Hz são métricas diferentes.
* Um monitor de 144 Hz não garante 144 FPS.
* **SEMPRE compare FPS produzido com refresh rate desejado.**

# Estados de Avaliação

## EXCELENTE

* Média alta.
* 1% low próximo da média.
* Frametime consistente.

## ADEQUADO

* Média e lows coerentes com o objetivo.

## ADEQUADO COM RESTRIÇÕES

* Média alta, mas lows significativamente inferiores.

## NÃO RECOMENDADO

* Stutter frequente ou lows incompatíveis com o objetivo.

## VALIDAÇÃO NECESSÁRIA

* Apenas FPS médio disponível.

# Regra de Decisão para IA

* **1. Verifique FPS médio.**
* **2. Verifique 1% low.**
* **3. Verifique 0.1% low quando disponível.**
* **4. Analise frametime.**
* **5. Identifique stutters recorrentes.**
* **6. Compare com refresh rate.**
* **7. Classifique a experiência.**

# Formato Obrigatório

**Desempenho: 120 FPS médios, 96 FPS em 1% low e frametime consistente — experiência ADEQUADA para 1080p/120 Hz.**

ou

**Desempenho: 140 FPS médios, porém 1% low de 58 FPS e picos de frametime — média alta, mas consistência NÃO RECOMENDADA para competitivo.**

# Regra Final

* **NUNCA use FPS médio como única métrica.**
* **SEMPRE considere 1% low.**
* **SEMPRE considere frametime.**
* **NUNCA confunda FPS mínimo com 1% low.**
