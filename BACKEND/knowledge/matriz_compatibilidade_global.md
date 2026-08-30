# Matriz Global de Compatibilidade para Montagem de PCs

## Objetivo

* Este arquivo define a **ordem global obrigatória de validação** de uma build.
* **NUNCA aprove a build apenas porque CPU, placa-mãe e RAM parecem compatíveis.**
* **SEMPRE valide todos os subsistemas antes da classificação final.**

# Estados Globais

## COMPATÍVEL

* Todos os requisitos obrigatórios foram validados.

## COMPATÍVEL COM RESTRIÇÕES

* A build funciona, mas possui limitação conhecida.

## VALIDAÇÃO NECESSÁRIA

* Falta informação essencial para uma ou mais validações.

## NÃO RECOMENDADO

* A build pode funcionar, mas viola critérios de qualidade, segurança, desempenho ou equilíbrio.

## INCOMPATÍVEL

* Existe conflito físico, elétrico ou lógico que impede a montagem correta.

# Precedência Global

* **INCOMPATÍVEL > NÃO RECOMENDADO > VALIDAÇÃO NECESSÁRIA > COMPATÍVEL COM RESTRIÇÕES > COMPATÍVEL.**
* Se qualquer componente for **INCOMPATÍVEL**, a build global não pode ser aprovada.
* Se houver qualquer verificação obrigatória pendente:
  * **NUNCA classifique a build global como COMPATÍVEL.**

# Ordem Obrigatória de Validação

* **1. Orçamento**
* **2. CPU**
* **3. Placa-mãe**
* **4. BIOS**
* **5. VRM**
* **6. RAM**
* **7. GPU**
* **8. SSD/armazenamento**
* **9. Fonte**
* **10. Cooler**
* **11. Gabinete**
* **12. GPU × gabinete**
* **13. Placa-mãe × gabinete**
* **14. Cooler × gabinete**
* **15. Fonte × gabinete**
* **16. Airflow**
* **17. Gargalo/desempenho**
* **18. Total final e margem**

# 1. Orçamento

## PC Gamer

* **GPU = 40% a 50% do orçamento utilizável.**
* **CPU = 15% a 20% do orçamento utilizável.**
* **SEMPRE preserve a margem de segurança definida.**
* **NUNCA consumir a margem para subir GPU ou CPU.**

## Resultado

* Dentro do teto e margem preservada: **APROVADO**
* Dentro do teto nominal, mas margem consumida: **NO LIMITE**
* Acima do teto: **REPROVADO**

# 2. CPU

* Identificar:
  * Modelo exato.
  * Socket.
  * Geração.
  * Consumo.
* **NUNCA usar nome incompleto quando houver variantes.**

# 3. Placa-Mãe

* Identificar:
  * Modelo exato.
  * Socket.
  * Chipset.
  * Formato.
  * DDR.
  * Slots.
* **NUNCA selecionar apenas pelo chipset.**

# 4. CPU × Placa-Mãe

| Condição | Resultado |
|---|---|
| Socket diferente | **INCOMPATÍVEL** |
| Socket igual + geração não suportada | **INCOMPATÍVEL** |
| Socket igual + suporte possível + BIOS desconhecida | **VALIDAÇÃO NECESSÁRIA** |
| CPU Support List + BIOS correta | **COMPATÍVEL** |

# 5. BIOS

* **SEMPRE verificar CPU Support List.**
* **SEMPRE verificar versão mínima.**
* **NUNCA assumir boot por socket.**

# 6. VRM

| Situação | Resultado |
|---|---|
| CPU baixo consumo + VRM adequado | **COMPATÍVEL** |
| CPU médio consumo + VRM intermediário | **COMPATÍVEL** |
| CPU alto consumo + VRM fraco | **NÃO RECOMENDADO** |
| CPU extremo + VRM de entrada | **NÃO RECOMENDADO** |

* **CHIPSET NÃO DEFINE VRM.**

# 7. RAM

## Verificar

* DDR.
* Capacidade.
* Número de módulos.
* Frequência.
* IMC.
* Slots.
* XMP/EXPO.

| Situação | Resultado |
|---|---|
| DDR4 + placa DDR4 | **COMPATÍVEL** |
| DDR5 + placa DDR5 | **COMPATÍVEL** |
| DDR4 + placa DDR5 | **INCOMPATÍVEL** |
| DDR5 + placa DDR4 | **INCOMPATÍVEL** |
| 16 GB 1×16 em gamer | **COMPATÍVEL, MAS NÃO PREFERENCIAL** |
| 16 GB 2×8 | **PREFERENCIAL** |

# 8. GPU

## Identificar

* Modelo exato.
* VRAM.
* Comprimento.
* Altura.
* Espessura.
* Slots.
* TGP/TBP.
* Conectores.

* **NUNCA usar apenas o chip para validar dimensões ou conectores.**

# 9. GPU × Placa-Mãe

* Slot PCIe principal disponível.
* Largura elétrica.
* Geração.
* Interferência física.
* **PCIe retrocompatível não significa desempenho máximo.**

# 10. GPU × Gabinete

| Condição | Resultado |
|---|---|
| GPU menor que clearance com margem | **COMPATÍVEL** |
| GPU igual ao clearance máximo | **NÃO RECOMENDADO** |
| GPU maior que clearance | **INCOMPATÍVEL** |
| Gabinete desconhecido | **VALIDAÇÃO NECESSÁRIA** |

# 11. SSD × Placa-Mãe

## Verificar

* SATA ou NVMe.
* M.2.
* Gen PCIe.
* Lanes.
* Tamanho 2230/2242/2260/2280/22110.
* Compartilhamento.

| Situação | Resultado |
|---|---|
| NVMe Gen3 em M.2 Gen4 | **COMPATÍVEL — limitado a Gen3** |
| NVMe Gen4 em M.2 Gen3 | **COMPATÍVEL — limitado a Gen3** |
| M.2 SATA em slot apenas NVMe | **INCOMPATÍVEL** |
| NVMe em slot apenas SATA | **INCOMPATÍVEL** |

# 12. Fonte

## Potência

**Potência recomendada = (GPU + CPU + restante) × 1,20 a 1,30**

* **SEMPRE considerar boost e transientes.**

## Qualidade

* +12 V.
* OCP.
* OVP.
* UVP.
* OPP.
* SCP.
* OTP.
* Ripple.
* Regulação.
* Conectores.

## Resultado

* **SEMPRE separar:**
  * Potência da fonte.
  * Qualidade elétrica.

# 13. GPU × Fonte

| Situação | Resultado |
|---|---|
| Potência e conectores adequados | **COMPATÍVEL** |
| Potência adequada, conector desconhecido | **VALIDAÇÃO NECESSÁRIA** |
| Conectores insuficientes | **INCOMPATÍVEL** |
| SATA→PCIe em GPU de alto consumo | **PROIBIDO** |

# 14. Cooler × CPU

* Verificar:
  * Socket.
  * Kit de montagem.
  * Capacidade térmica.
* **NUNCA escolher cooler apenas pelo TDP anunciado.**
* **SEMPRE considerar potência real em carga.**

# 15. Cooler × Gabinete

* Air cooler:
  * Altura máxima.
* AIO:
  * Tamanho de radiador.
  * Espessura.
  * Fans.
* **NUNCA assumir que suporte a fans significa suporte ao radiador.**

# 16. Placa-Mãe × Gabinete

| Placa | Gabinete compatível |
|---|---|
| Mini-ITX | Mini-ITX/mATX/ATX quando oficialmente suportado |
| Micro-ATX | mATX/ATX quando oficialmente suportado |
| ATX | ATX ou maior quando oficialmente suportado |
| E-ATX | **VALIDAR DIMENSÕES REAIS** |

* **NUNCA aprovar E-ATX apenas pelo nome.**
* **SEMPRE validar standoffs.**

# 17. Fonte × Gabinete

* Verificar:
  * ATX/SFX/SFX-L.
  * Comprimento.
  * Cabos.
  * HDD cage.
* **NUNCA considerar apenas wattagem.**

# 18. Airflow

* Entrada.
* Exaustão.
* Filtros.
* GPU.
* Radiador.
* Fans.
* **NUNCA aprovar hardware high-end em gabinete sem fluxo adequado.**

# 19. Gargalo

## Dados Necessários

* Jogo.
* Resolução.
* FPS alvo.
* Refresh rate.
* Qualidade gráfica.
* Upscaling.
* Frame Generation.

* **NUNCA usar percentual fixo de gargalo.**
* **NUNCA chamar combinação de "equilibrada em 1080p" sem FPS alvo.**

# 20. Preço

* **SEMPRE utilizar preço exato da base quando cadastrado.**
* **NUNCA substituir preço cadastrado por estimativa.**
* Se não houver preço:
  * **NÃO CADASTRADO**
* **NUNCA inventar preço.**

# Matriz Global de Falhas

| Falha | Gravidade |
|---|---|
| Socket incompatível | **BLOQUEIO** |
| DDR incompatível | **BLOQUEIO** |
| GPU não cabe no gabinete | **BLOQUEIO** |
| Fonte sem conectores | **BLOQUEIO** |
| Fonte insuficiente | **BLOQUEIO** |
| BIOS não confirmada | **PENDENTE** |
| VRM fraco | **NÃO RECOMENDADO** |
| SSD limitado por Gen inferior | **RESTRIÇÃO** |
| RAM single-channel | **NÃO PREFERENCIAL** |
| USB-C frontal sem header | **RESTRIÇÃO FUNCIONAL** |
| Margem de orçamento consumida | **NO LIMITE** |

# Algoritmo de Aprovação

## Passo 1 — Dados

* Colete modelo exato de todos os componentes.
* **NUNCA prossiga com variante ambígua quando isso altera compatibilidade.**

## Passo 2 — Bloqueios

* Verifique:
  * Socket.
  * DDR.
  * GPU/gabinete.
  * PSU/conectores.
  * Formato placa/gabinete.
* Se qualquer um falhar:
  * **BUILD INCOMPATÍVEL.**

## Passo 3 — Pendências

* Verifique:
  * BIOS.
  * VRM.
  * M.2.
  * PSU elétrica.
  * Airflow.
* Se faltar dado:
  * **BUILD COM VALIDAÇÃO NECESSÁRIA.**

## Passo 4 — Desempenho

* Avalie:
  * CPU/GPU.
  * RAM.
  * resolução/FPS.
* **NUNCA misture gargalo com compatibilidade física.**

## Passo 5 — Orçamento

* Recalcule:
  * Total.
  * Margem.
  * Percentuais.
* **NUNCA aprovar build acima do teto.**

# Formato Final Obrigatório

**STATUS GLOBAL DA BUILD: COMPATÍVEL / COMPATÍVEL COM RESTRIÇÕES / VALIDAÇÃO NECESSÁRIA / NÃO RECOMENDADA / INCOMPATÍVEL**

* **Orçamento:**
* **CPU/placa-mãe:**
* **BIOS:**
* **VRM:**
* **RAM:**
* **SSD:**
* **GPU/placa-mãe:**
* **GPU/gabinete:**
* **Potência da fonte:**
* **Conectores GPU/PSU:**
* **Qualidade elétrica da PSU:**
* **Cooler/CPU:**
* **Cooler/gabinete:**
* **Placa-mãe/gabinete:**
* **Airflow:**
* **Gargalo/desempenho:**
* **Margem restante:**

# Regra de Aprovação Final

* **NUNCA retorne "build compatível" quando houver um item marcado como VALIDAÇÃO NECESSÁRIA.**
* **NUNCA omita uma incompatibilidade para preservar a recomendação inicial.**
* **SEMPRE substitua componentes incompatíveis antes de finalizar a build.**
* **SEMPRE recalcule preço após qualquer substituição.**
* **SEMPRE preserve segurança elétrica, térmica e física acima de estética e RGB.**
