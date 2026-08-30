# VRAM de GPU, Resolução, Texturas e Uso Gráfico

## Regra Fundamental

* **NUNCA escolha GPU apenas pela quantidade de VRAM.**
* **NUNCA ignore VRAM ao recomendar resolução e qualidade gráfica.**
* **SEMPRE considere resolução, texturas, ray tracing, mods e jogo alvo.**
* **SEMPRE diferencie capacidade de VRAM de desempenho bruto da GPU.**

# O que a VRAM Armazena

* Texturas.
* Framebuffers.
* Geometria.
* Shadow maps.
* Buffers de ray tracing.
* Dados temporais.
* Recursos de pós-processamento.
* **VRAM insuficiente pode causar stutter, streaming agressivo de assets e queda de qualidade.**

# 4 GB

* Adequado principalmente para:
  * Jogos leves.
  * E-sports.
  * GPUs de entrada.
* Em jogos modernos pesados:
  * **LIMITANTE**.
* **NÃO RECOMENDADO para 1440p moderno em qualidade alta.**

# 6 GB

* Pode atender:
  * 1080p em jogos moderados.
* Pode exigir redução de:
  * Texturas.
  * Ray tracing.
* **SEMPRE considerar o jogo específico.**

# 8 GB

* Ainda utilizável em 1080p.
* Pode funcionar em 1440p com ajustes.
* Jogos recentes em texturas ultra podem ultrapassar a capacidade.
* **NUNCA afirmar que 8 GB é sempre suficiente para 1440p Ultra.**

# 10–12 GB

* Boa faixa para:
  * 1080p alto/ultra.
  * 1440p.
* 12 GB oferece margem superior para texturas e jogos pesados.
* **SEMPRE considerar desempenho da GPU além da VRAM.**

# 16 GB

* Faixa robusta para:
  * 1440p.
  * 4K em várias GPUs capazes.
  * Ray tracing e texturas pesadas.
* **NUNCA assumir que qualquer GPU de 16 GB é rápida para 4K.**

# 20–24 GB ou Mais

* Útil em:
  * 4K high-end.
  * Criação.
  * IA.
  * Render.
  * Mods pesados.
* **NUNCA comprar apenas por capacidade se a GPU não possuir desempenho adequado ao uso.**

# Resolução

## 1080p

* Exige menor memória de framebuffer que resoluções superiores.
* 8 GB pode ser suficiente em muitos jogos.
* **SEMPRE considerar texturas e RT.**

## 1440p

* Aumenta carga de GPU e memória.
* **PREFIRA 10–12 GB ou mais para maior longevidade em jogos pesados, quando o desempenho da GPU justificar.**
* 8 GB pode funcionar com ajustes.

## 4K

* Aumenta fortemente:
  * Carga de rasterização.
  * Buffers.
  * Uso de memória.
* **PREFIRA 12–16 GB ou mais em GPUs realmente capazes de 4K.**
* **NUNCA usar VRAM como único critério.**

# Texturas

* Texturas altas podem consumir muita VRAM sem alterar enormemente o cálculo de shaders.
* Quando VRAM acaba:
  * Dados podem ser movidos via PCIe para RAM.
  * Pode ocorrer stutter.
* **SEMPRE reduzir texturas antes de concluir que a GPU inteira é insuficiente.**

# Ray Tracing

* Pode aumentar uso de VRAM.
* Estruturas BVH e buffers adicionais ocupam memória.
* **SEMPRE considerar RT ao dimensionar VRAM.**

# Frame Generation

* Pode adicionar buffers.
* **NUNCA tratar Frame Generation como solução para falta de VRAM.**

# Upscaling

* DLSS/FSR/XeSS reduzem resolução interna.
* Podem diminuir parte da carga gráfica.
* O impacto na VRAM varia.
* **NUNCA assumir que upscaling elimina limitações de memória.**

# Mods

* Packs de textura e mods gráficos podem elevar fortemente VRAM.
* **SEMPRE aumentar margem de VRAM para usuários que utilizem mods pesados.**

# VRAM Alocada vs VRAM Usada

* Jogos podem reservar mais memória do que realmente necessitam.
* **NUNCA usar apenas "VRAM alocada" como prova de falta de memória.**
* Avaliar:
  * Stutter.
  * Frametime.
  * Queda de texturas.
  * Uso real quando disponível.

# PCIe e Falta de VRAM

* Quando assets precisam transitar constantemente entre RAM e VRAM:
  * Latência aumenta.
* **NUNCA considerar RAM do sistema equivalente a VRAM local.**

# GPU com Mais VRAM vs GPU Mais Rápida

* Exemplo conceitual:
  * GPU A: 16 GB, desempenho menor.
  * GPU B: 12 GB, desempenho muito maior.
* A melhor depende do workload.
* **NUNCA escolher automaticamente GPU A apenas por ter mais VRAM.**

# Perfil por Resolução

| Resolução | Faixa de VRAM de referência | Regra |
|---|---:|---|
| **1080p** | **6–8 GB ou mais** | Depende do jogo e qualidade |
| **1440p** | **8–12 GB ou mais** | Preferir margem maior em AAA |
| **4K** | **12–16 GB ou mais** | GPU também precisa ter desempenho bruto adequado |
| **Mods/produção** | **16 GB+ quando necessário** | Dimensionar pelo workload |

* **Estas faixas são referências, NÃO garantias universais.**

# Sinais de VRAM Insuficiente

* Stutter ao virar câmera.
* Texturas carregando lentamente.
* Queda brusca de 1% low.
* Assets em qualidade inferior.
* Crash por memória em casos extremos.
* **NUNCA atribuir todo stutter à VRAM sem diagnóstico.**

# Estados

## ADEQUADA

* VRAM suficiente para resolução e qualidade pretendidas.

## ADEQUADA COM RESTRIÇÕES

* Exige redução de texturas/RT.

## VALIDAÇÃO NECESSÁRIA

* Jogo ou resolução não informados.

## NÃO RECOMENDADA

* VRAM claramente abaixo da exigência típica do cenário.

# Regra de Decisão para IA

* **1. Identifique GPU exata.**
* **2. Identifique VRAM.**
* **3. Identifique resolução.**
* **4. Identifique qualidade gráfica.**
* **5. Identifique jogo.**
* **6. Verifique RT.**
* **7. Verifique mods.**
* **8. Considere upscaling.**
* **9. Avalie desempenho bruto.**
* **10. Classifique.**

# Formato Obrigatório

**VRAM/resolução: ADEQUADA — 12 GB oferecem margem coerente para 1440p no cenário informado, sujeito ao desempenho da GPU e às configurações do jogo.**

ou

**VRAM/resolução: ADEQUADA COM RESTRIÇÕES — 8 GB podem exigir redução de texturas em determinados jogos modernos em 1440p.**

# Regra Final

* **NUNCA use VRAM isoladamente para classificar GPU.**
* **SEMPRE combinar VRAM + desempenho + resolução + jogo.**
* **NUNCA prometer qualidade Ultra universal por quantidade de memória.**
