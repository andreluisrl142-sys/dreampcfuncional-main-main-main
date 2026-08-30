# Compatibilidade entre Monitor, GPU, Resolução e Taxa de Atualização

## Regra Fundamental

* **SEMPRE dimensione GPU considerando resolução e refresh rate do monitor.**
* **NUNCA recomende uma GPU sem considerar FPS alvo quando o usuário informar o monitor.**
* **NUNCA confunda Hz do monitor com FPS garantido pela GPU.**
* **SEMPRE validar conectores e largura de banda de vídeo.**

# Resolução

## 1080p

* 1920×1080.
* Menor carga gráfica que 1440p e 4K.
* Em refresh elevado:
  * CPU ganha importância.

## 1440p

* 2560×1440.
* Aproximadamente 1,78× os pixels de 1080p.
* Exige maior desempenho de GPU.

## 4K

* 3840×2160.
* 4× os pixels de 1080p.
* **SEMPRE priorizar GPU forte.**

# Refresh Rate

## 60 Hz

* Monitor atualiza até 60 vezes/s.
* Para aproveitar totalmente:
  * Alvo aproximado de até 60 FPS ou mais conforme sincronização.

## 120 Hz

* Adequado para maior fluidez.
* Exige mais desempenho que 60 Hz.

## 144/165 Hz

* Comum em gaming competitivo/intermediário.
* **SEMPRE verificar capacidade de CPU e GPU para FPS elevado.**

## 240 Hz

* Forte exigência de CPU em 1080p.
* GPU também precisa acompanhar.
* **NUNCA recomendar CPU fraca para e-sports 240 Hz.**

## 360 Hz+

* Extremamente dependente de latência e CPU.
* **NUNCA prometer uso pleno do monitor apenas pela GPU.**

# FPS vs Hz

* FPS = quadros produzidos pela GPU/CPU.
* Hz = atualizações do monitor.
* **NUNCA trate 144 Hz como garantia de 144 FPS.**
* **NUNCA trate FPS acima do refresh como inútil em todos os casos; pode reduzir latência em jogos competitivos.**

# Frame Time

**Frame time aproximado = 1000 / FPS**

| FPS | Frame time |
|---:|---:|
| 60 | 16,67 ms |
| 120 | 8,33 ms |
| 144 | 6,94 ms |
| 165 | 6,06 ms |
| 240 | 4,17 ms |
| 360 | 2,78 ms |

# DisplayPort e HDMI

## Regra

* **SEMPRE verificar versão da saída da GPU e entrada do monitor.**
* **SEMPRE considerar resolução, refresh, profundidade de cor e chroma.**
* **NUNCA presumir que qualquer HDMI suporta qualquer modo.**

# DisplayPort

* Pode oferecer alta largura de banda.
* Versão e implementação variam.
* **SEMPRE validar GPU, cabo e monitor.**

# HDMI

* Capacidade depende da versão e implementação.
* **NUNCA usar apenas o formato físico do conector para inferir largura de banda.**

# Cabo

* Cabo inadequado pode limitar:
  * Resolução.
  * Refresh.
  * HDR.
* **SEMPRE utilizar cabo compatível com o modo desejado.**

# Adaptive Sync

## FreeSync

* Tecnologia de taxa variável.
* Pode reduzir tearing e stutter dentro da faixa suportada.

## G-SYNC / Compatible

* Pode operar via VRR conforme monitor/GPU.
* **SEMPRE verificar compatibilidade específica.**
* **NUNCA assumir VRR perfeito apenas por marketing.**

# V-Sync

* Pode eliminar tearing.
* Pode aumentar latência.
* **SEMPRE considerar objetivo do usuário.**

# HDR

* HDR real depende de:
  * Painel.
  * Brilho.
  * Contraste.
  * Local dimming.
  * Profundidade de cor.
* **NUNCA classificar HDR apenas por selo básico.**

# 1080p + GPU Forte

* Pode se tornar CPU-bound em FPS elevado.
* **SEMPRE considerar refresh rate.**

# 1440p + GPU Intermediária/Forte

* Exige equilíbrio.
* Boa faixa para GPUs intermediárias/fortes.

# 4K + GPU

* GPU é normalmente principal limitador.
* **SEMPRE considerar VRAM e upscaling.**
* **NUNCA assumir 4K 144 Hz nativo apenas pela presença de HDMI/DP compatível.**

# Upscaling

* Pode aumentar FPS em:
  * 1440p.
  * 4K.
* **SEMPRE diferenciar resolução de saída e resolução interna.**

# Frame Generation

* Pode elevar FPS exibido.
* Não substitui FPS base alto em competitivo.
* **NUNCA usar Frame Generation como justificativa única para monitor 240/360 Hz.**

# VRAM

* Monitor de maior resolução pode aumentar demanda.
* **SEMPRE combinar com arquivo de VRAM × resolução.**

# Gargalo

* Monitor altera objetivo de desempenho.
* Exemplo:
  * 1080p 60 Hz.
  * 1080p 240 Hz.
* São workloads muito diferentes.
* **NUNCA classificar ambos da mesma forma.**

# Perfis de Pareamento

| Monitor | Perfil de hardware |
|---|---|
| 1080p 60–120 Hz | CPU/GPU intermediários |
| 1080p 144–240 Hz | CPU forte + GPU adequada |
| 1080p 360 Hz+ | CPU high-end para e-sports + GPU capaz |
| 1440p 120–180 Hz | Equilíbrio CPU/GPU |
| 4K 60–120 Hz | GPU forte, CPU intermediária/forte |
| 4K 144 Hz+ | GPU high-end + interface/cabo adequados |

# Estados

## ADEQUADO

* GPU e CPU coerentes com resolução/Hz alvo.

## ADEQUADO COM RESTRIÇÕES

* Exige:
  * DLSS/FSR/XeSS.
  * Redução gráfica.
  * Frame Generation.

## VALIDAÇÃO NECESSÁRIA

* Refresh rate desconhecido.
* Conector/versão desconhecidos.

## NÃO RECOMENDADO

* GPU muito fraca para resolução/FPS desejado.
* CPU muito fraca para refresh competitivo.

# Regra de Decisão para IA

* **1. Identifique resolução.**
* **2. Identifique refresh rate.**
* **3. Identifique GPU.**
* **4. Identifique CPU.**
* **5. Identifique jogo/FPS alvo.**
* **6. Verifique VRAM.**
* **7. Verifique saída da GPU.**
* **8. Verifique entrada do monitor.**
* **9. Verifique cabo.**
* **10. Considere VRR/HDR.**
* **11. Classifique.**

# Formato Obrigatório

**Monitor/GPU: ADEQUADO — 1440p 165 Hz é coerente com a GPU para o perfil de jogo informado, embora FPS máximo dependa do título e das configurações.**

ou

**Monitor/GPU: VALIDAÇÃO NECESSÁRIA — resolução conhecida, porém refresh rate não informado; não é possível dimensionar corretamente o FPS alvo.**

# Regra Final

* **NUNCA avaliar GPU sem resolução quando o monitor for conhecido.**
* **NUNCA avaliar gargalo sem refresh rate.**
* **NUNCA confundir Hz com FPS.**
* **SEMPRE validar interface e cabo.**
