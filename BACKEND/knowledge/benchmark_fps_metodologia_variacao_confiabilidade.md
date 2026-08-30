# Benchmark de FPS: Metodologia, Variação e Confiabilidade

## Regra Fundamental

* **NUNCA trate um único benchmark como verdade absoluta.**
* **SEMPRE compare testes realizados em condições equivalentes.**
* **SEMPRE considere margem de variação.**
* **NUNCA invente FPS quando não houver dado confiável.**

# Variáveis Obrigatórias

* CPU.
* GPU.
* RAM.
* Resolução.
* Preset.
* Ray tracing.
* Upscaling.
* Frame Generation.
* Versão do jogo.
* Driver.
* Sistema operacional.
* Área/cena testada.

# Benchmark Integrado

* Usa sequência pré-definida do jogo.
* Vantagem:
  * Boa repetibilidade.
* Limitação:
  * Pode não representar gameplay real.

# Gameplay Manual

* Pode representar melhor uso real.
* Menor repetibilidade.
* **SEMPRE executar múltiplas passagens quando possível.**

# Número de Execuções

* Uma única execução pode conter ruído.
* **PREFIRA múltiplas execuções e média/mediana.**
* **NUNCA conclua diferença de poucos pontos percentuais com apenas uma passagem.**

# Margem de Erro

* Diferenças pequenas podem vir de:
  * Temperatura.
  * Clock.
  * Background.
  * Run-to-run variance.
* **NUNCA classifique 102 FPS como significativamente melhor que 100 FPS sem contexto estatístico.**

# Warm-Up

* Primeira execução pode incluir:
  * Compilação.
  * Cache frio.
  * Loading.
* **SEMPRE considerar warm-up quando necessário.**

# Driver

* Drivers podem alterar desempenho.
* **SEMPRE registrar versão quando comparação for rigorosa.**

# Patch do Jogo

* Updates podem alterar:
  * Performance.
  * shaders.
  * uso de CPU.
* **NUNCA misture benchmark antigo e atual sem aviso.**

# Windows e Background

* Processos podem interferir.
* **SEMPRE minimizar carga externa em benchmark controlado.**

# Temperatura

* Hardware quente pode reduzir boost.
* **SEMPRE monitorar temperatura e clocks.**

# Power Limit

* Perfis de energia alteram resultados.
* **SEMPRE manter configuração consistente.**

# RAM

* Frequência, timings e canais alteram FPS.
* **SEMPRE registrar configuração da memória.**

# CPU de Teste em Benchmark de GPU

* CPU muito lenta pode esconder diferença entre GPUs.
* **SEMPRE usar CPU suficientemente forte quando objetivo for comparar GPUs.**

# GPU de Teste em Benchmark de CPU

* GPU muito lenta pode esconder diferença entre CPUs.
* **SEMPRE reduzir gargalo de GPU quando objetivo for comparar CPUs.**

# Média, 1% Low e Frametime

* Benchmark confiável deve preferencialmente registrar:
  * Média.
  * 1% low.
  * Frametime.
* **NUNCA publicar apenas média quando a estabilidade for relevante.**

# Fontes Diferentes

* Dois reviewers podem obter resultados diferentes.
* Motivos:
  * Cena.
  * Patch.
  * BIOS.
  * RAM.
  * Driver.
* **NUNCA misture números de fontes diferentes como se fossem mesma metodologia.**

# Estimativa de FPS

* Se não houver benchmark direto:
  * Pode ser feita estimativa.
* **SEMPRE rotule explicitamente como ESTIMATIVA.**
* **NUNCA apresente estimativa como medição real.**

# Interpolação

* Usar GPU semelhante pode ajudar.
* Porém scaling não é perfeitamente linear.
* **NUNCA extrapole FPS linearmente por TFLOPS, clocks ou número de cores.**

# Banco de Dados do DreamPC

## Cada registro de FPS deveria conter

* Jogo.
* CPU.
* GPU.
* RAM.
* Resolução.
* Preset.
* RT.
* Upscaling.
* FG.
* FPS médio.
* 1% low.
* Fonte.
* Data.
* Versão do jogo, quando disponível.

# Confiança

## ALTA

* Benchmark direto.
* Configuração completa.
* Múltiplas execuções.
* Fonte confiável.

## MÉDIA

* Benchmark direto, mas faltam detalhes menores.

## BAIXA

* Estimativa.
* Hardware semelhante.
* Configuração incompleta.

# Estados

## MEDIDO

* Resultado direto de benchmark.

## ESTIMADO

* Inferência a partir de dados relacionados.

## NÃO DETERMINADO

* Dados insuficientes.

# Regra de Decisão para IA

* **1. Procure benchmark direto.**
* **2. Verifique hardware.**
* **3. Verifique resolução/preset.**
* **4. Verifique RT/upscaling/FG.**
* **5. Verifique versão.**
* **6. Verifique média e lows.**
* **7. Classifique confiança.**
* **8. Se estimar, rotule como estimativa.**

# Formato Obrigatório

**FPS MEDIDO — 1080p High, RT off, DLSS off: 132 FPS médios, 104 FPS em 1% low.**

ou

**FPS ESTIMADO — não há benchmark direto dessa combinação; valor aproximado baseado em hardware semelhante. NÃO tratar como medição real.**

# Regra Final

* **NUNCA invente benchmark.**
* **NUNCA esconda que um valor é estimado.**
* **SEMPRE preserve metodologia.**
* **SEMPRE diferencie medido de estimado.**
