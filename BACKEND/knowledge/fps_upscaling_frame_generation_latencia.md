# FPS com Upscaling, Frame Generation e Latência

## Regra Fundamental

* **NUNCA trate FPS gerado por Frame Generation como equivalente a FPS renderizado nativamente.**
* **SEMPRE diferencie FPS base de FPS exibido.**
* **SEMPRE informe tecnologia e modo de upscaling.**
* **NUNCA use Frame Generation para esconder FPS base inadequado.**

# Renderização Nativa

* Cada frame exibido é renderizado diretamente pelo pipeline tradicional.
* Serve como base de comparação.

# Upscaling

* Renderiza internamente em resolução inferior e reconstrói a imagem para resolução de saída.
* Exemplos:
  * DLSS.
  * FSR.
  * XeSS.

# Modos de Upscaling

* Quality.
* Balanced.
* Performance.
* Ultra Performance, quando disponível.
* **NUNCA compare Quality e Performance como se tivessem a mesma qualidade de imagem.**

# FPS Base

* FPS produzido antes da geração de frames.
* Determina grande parte da responsividade real.
* **SEMPRE informe FPS base quando Frame Generation estiver ativo.**

# Frame Generation

* Cria frames intermediários.
* Pode aumentar FPS exibido.
* Não reduz toda a latência do pipeline na mesma proporção.

## Exemplo

* FPS base: 60.
* Com FG: 100–120 FPS exibidos.
* A sensação de movimento pode melhorar.
* A responsividade não se torna equivalente a 100–120 FPS nativos.

# Latência

* Depende de:
  * FPS base.
  * CPU.
  * GPU.
  * fila de renderização.
  * tecnologias de redução de latência.
* **NUNCA use FPS exibido sozinho para inferir input latency.**

# Reflex / Anti-Lag e Tecnologias Semelhantes

* Podem reduzir fila e latência em determinados cenários.
* **NUNCA trate como compensação completa para FPS base muito baixo.**

# FPS Base Muito Baixo

* Se base estiver em 25–30 FPS:
  * FG pode elevar contador.
  * Controle ainda pode parecer lento.
  * Artefatos podem aumentar.

## Regra

* **NUNCA recomende FG como solução principal para tornar 20–30 FPS base em experiência competitiva.**

# Qualidade de Imagem

* Upscaling pode apresentar:
  * Ghosting.
  * Shimmering.
  * Artefatos temporais.
  * Perda de detalhes.
* Qualidade depende da implementação e resolução base.

# 1080p

* Modos agressivos de upscaling podem partir de resolução interna muito baixa.
* **PREFIRA Quality quando possível.**
* **NUNCA recomende Ultra Performance em 1080p como padrão.**

# 1440p

* Upscaling pode oferecer bom equilíbrio.
* Quality geralmente preserva melhor imagem.

# 4K

* Upscaling possui mais dados de saída para reconstrução.
* Pode ser especialmente útil.
* **SEMPRE considerar desempenho nativo e qualidade desejada.**

# Ray Tracing

* Upscaling e FG podem ajudar a recuperar FPS perdido por RT.
* **NUNCA diga que tornam RT "grátis".**

# Benchmark com FG

* Deve informar:
  * FPS base.
  * FPS com FG.
  * Latência, quando disponível.
  * Modo de upscaling.

# Comparação Correta

## Exemplo

* GPU A:
  * 70 FPS nativos.
* GPU B:
  * 45 FPS base.
  * 90 FPS com FG.

* **NUNCA conclua automaticamente que GPU B é mais rápida para controle/responsividade.**

# Estados

## EXCELENTE

* FPS base já adequado e FG melhora fluidez visual.

## ADEQUADO

* FPS base aceitável e upscaling/FG ajudam a atingir refresh alvo.

## ADEQUADO COM RESTRIÇÕES

* FPS base baixo, mas ainda jogável.

## NÃO RECOMENDADO

* FPS base muito baixo e dependência extrema de FG.

# Regra de Decisão para IA

* **1. Identifique FPS nativo.**
* **2. Identifique modo de upscaling.**
* **3. Identifique FPS base com upscaling.**
* **4. Identifique FG.**
* **5. Identifique FPS exibido.**
* **6. Considere latência.**
* **7. Considere artefatos.**
* **8. Compare com uso competitivo/single player.**
* **9. Classifique.**

# Formato Obrigatório

**Desempenho com FG: 65 FPS base e aproximadamente 110 FPS exibidos — ADEQUADO para single player, mas os 110 FPS não devem ser tratados como equivalentes a 110 FPS nativos em latência.**

# Regra Final

* **SEMPRE informe FPS base.**
* **NUNCA compare FPS com FG diretamente a FPS nativo sem contexto.**
* **NUNCA use FG para mascarar desempenho base insuficiente.**
