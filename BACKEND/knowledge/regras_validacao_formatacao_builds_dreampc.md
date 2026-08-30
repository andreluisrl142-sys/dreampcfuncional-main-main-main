# Regras de Validação e Formatação de Builds do DreamPC

## Regra Fundamental

* **NUNCA classifique uma build inteira como COMPATÍVEL apenas porque os componentes principais utilizam interfaces ou soquetes compatíveis.**
* **SEMPRE valide cada subsistema separadamente.**
* **SEMPRE diferencie compatibilidade física, compatibilidade elétrica, compatibilidade lógica, adequação térmica, adequação de potência e equilíbrio de desempenho.**
* **NUNCA transforme ausência de informação em aprovação.**
* **Quando faltar informação obrigatória, utilize o estado VALIDAÇÃO NECESSÁRIA.**

## Estados Obrigatórios de Validação

* **COMPATÍVEL**
  * Todos os requisitos obrigatórios conhecidos foram atendidos.
* **COMPATÍVEL COM RESTRIÇÕES**
  * O componente funciona, mas existe limitação de desempenho, frequência, lanes, BIOS, temperatura ou outro fator conhecido.
* **VALIDAÇÃO NECESSÁRIA**
  * Faltam dados essenciais para aprovação completa.
* **NÃO RECOMENDADO**
  * Pode funcionar, mas viola uma diretriz de qualidade, estabilidade, desempenho, térmica ou segurança.
* **INCOMPATÍVEL**
  * Existe conflito físico, elétrico, lógico ou de plataforma.

## Regra de Precedência

* **INCOMPATÍVEL sempre tem prioridade sobre qualquer outra classificação.**
* **NÃO RECOMENDADO tem prioridade sobre COMPATÍVEL quando houver risco de desempenho, térmica, VRM ou qualidade elétrica.**
* **VALIDAÇÃO NECESSÁRIA deve ser usada sempre que uma condição obrigatória ainda não tiver sido confirmada.**
* **NUNCA use COMPATÍVEL quando existir uma verificação obrigatória pendente.**

# Processador e Placa-Mãe

## Validação Obrigatória

* **SEMPRE verifique o modelo exato do processador.**
* **SEMPRE verifique o modelo exato da placa-mãe.**
* **SEMPRE confirme o soquete.**
* **SEMPRE confirme suporte do chipset à geração da CPU.**
* **SEMPRE confirme CPU Support List.**
* **SEMPRE confirme versão mínima de BIOS quando aplicável.**
* **SEMPRE valide VRM para CPUs de médio ou alto consumo.**
* **NUNCA escreva "compatível porque usam o mesmo socket" como justificativa final.**

## Formato Obrigatório

* Quando todos os requisitos forem confirmados:

**CPU/placa-mãe: COMPATÍVEL — soquete, chipset, BIOS e suporte oficial validados.**

* Quando o soquete e chipset forem coerentes, mas a BIOS não tiver sido confirmada:

**CPU/placa-mãe: VALIDAÇÃO NECESSÁRIA — plataforma compatível, porém confirmar CPU Support List e versão mínima de BIOS.**

# Memória RAM

## Identificação Obrigatória

* **SEMPRE informe a capacidade total.**
* **SEMPRE informe a quantidade de módulos.**
* **SEMPRE informe a capacidade por módulo.**
* **SEMPRE informe o padrão DDR.**
* **SEMPRE informe a velocidade em MT/s.**
* **SEMPRE informe se a configuração opera em single-channel ou dual-channel quando possível determinar.**
* **NUNCA escreva apenas "16 GB RAM 3200".**

## Formato Correto

* Exemplo recomendado:

**RAM: 16 GB DDR4-3200 — 2×8 GB — dual-channel.**

* Exemplo inadequado:

**RAM: 16 GB RAM 3200.**

## Regra de 1×16 GB vs 2×8 GB

* Para uma configuração total de 16 GB:
  * **PREFIRA 2×8 GB em dual-channel para PC gamer.**
* Para uma configuração total de 32 GB:
  * **PREFIRA 2×16 GB em dual-channel.**
* **NUNCA trate 1×16 GB como equivalente a 2×8 GB em largura de banda.**
* **NUNCA recomende single-channel quando um kit dual-channel equivalente estiver disponível dentro do orçamento.**

## Slots

* Em placas com quatro slots DIMM:
  * **PREFIRA A2 + B2 para dois módulos.**
* **SEMPRE siga o manual da placa-mãe caso a disposição recomendada seja diferente.**
* **NUNCA assuma A1 + A2 como dual-channel.**

## Frequência

* **SEMPRE trate DDR4-3200 como 3200 MT/s.**
* **NUNCA chame 3200 MT/s de clock físico de 3200 MHz.**
* **SEMPRE valide frequência suportada pelo IMC, placa-mãe e perfil XMP/EXPO.**

## Estado de Validação

* Se DDR, capacidade, quantidade de módulos e plataforma forem conhecidos:

**RAM: COMPATÍVEL — 16 GB DDR4-3200 em 2×8 GB, operando em dual-channel.**

* Se a capacidade total for conhecida, mas a quantidade de módulos não:

**RAM: VALIDAÇÃO NECESSÁRIA — confirmar se os 16 GB estão em 1×16 GB ou 2×8 GB. Para gaming, preferir 2×8 GB em dual-channel.**

# SSD e Armazenamento

## Identificação Obrigatória

* **SEMPRE informe o protocolo.**
* **SEMPRE informe o formato físico.**
* **SEMPRE informe a geração PCIe.**
* **SEMPRE informe a largura de pistas quando conhecida.**
* **SEMPRE identifique o slot M.2 específico da placa-mãe.**
* **NUNCA use apenas o chipset da placa-mãe para aprovar um SSD.**

## Regra de Retrocompatibilidade

* NVMe PCIe Gen3 pode funcionar em slot NVMe PCIe Gen4.
* NVMe PCIe Gen4 pode funcionar em slot NVMe PCIe Gen3.
* A velocidade é limitada pelo componente mais lento.
* **NUNCA classifique Gen3 em Gen4 como incompatível.**
* **NUNCA prometa desempenho Gen4 para SSD Gen3.**

## Validações Obrigatórias

* Confirmar:
  * Protocolo NVMe.
  * Slot M.2 PCIe/NVMe.
  * Geração PCIe.
  * Quantidade de lanes.
  * Comprimento físico do SSD.
  * Compartilhamento com portas SATA ou outros slots PCIe.
  * Suporte de boot quando necessário.

## Formato Obrigatório

* Quando validado:

**SSD: COMPATÍVEL — NVMe PCIe 3.0 operará em slot M.2 PCIe 4.0, limitado à velocidade Gen3.**

* Quando o slot específico ainda não tiver sido confirmado:

**SSD: VALIDAÇÃO NECESSÁRIA — NVMe PCIe 3.0 é retrocompatível com PCIe 4.0, porém é obrigatório confirmar o slot M.2 específico, protocolo e lanes da placa-mãe.**

# Fonte de Alimentação

## Regra de Dupla Validação

* **SEMPRE divida a análise da fonte em duas partes:**
  * Potência.
  * Qualidade elétrica.
* **NUNCA use apenas uma linha "Fonte: compatível".**

## Potência

* **SEMPRE calcule consumo estimado do sistema.**
* **SEMPRE aplique margem de potência adequada.**
* **SEMPRE considere CPU em boost e GPU em carga.**
* **SEMPRE considere restante da plataforma.**
* **NUNCA aprove uma fonte apenas porque possui wattagem superior ao consumo médio.**

## Qualidade Elétrica

* Verificar:
  * Modelo exato.
  * Potência real em +12 V.
  * OCP.
  * OVP.
  * UVP.
  * OPP.
  * SCP.
  * OTP quando aplicável.
  * Ripple.
  * Regulação de tensão.
  * Conectores.
  * Plataforma.
  * Garantia.
  * Testes independentes quando disponíveis.
* **NUNCA trate certificação 80 PLUS como prova isolada de qualidade.**

## Formato Obrigatório

* Exemplo:

**Potência da fonte: APROVADA — 650 W oferece margem suficiente para o consumo estimado.**

**Qualidade elétrica da PSU: VALIDAÇÃO NECESSÁRIA — confirmar modelo exato, capacidade de +12 V, proteções, conectores e testes da plataforma.**

* Se o modelo tiver sido completamente validado:

**Qualidade elétrica da PSU: COMPATÍVEL — modelo e proteções validados.**

# Cooler e Gabinete

## Regra de Separação

* **COOLER e GABINETE são categorias diferentes.**
* **NUNCA utilize o campo "COOLER / GABINETE" como se um único produto cumprisse automaticamente as duas funções.**
* **SEMPRE informe os dois componentes separadamente.**

## Formato Obrigatório

**COOLER: PC Cooler RZ400 V2**

**GABINETE: modelo exato do gabinete**

## Ausência de Gabinete

* Se o gabinete não tiver sido informado:

**GABINETE: NÃO DEFINIDO**

**Compatibilidade física da GPU: VALIDAÇÃO NECESSÁRIA — não é possível validar comprimento, altura, espessura, slots, airflow e cabos sem o modelo exato do gabinete.**

* **NUNCA aprove compatibilidade física da GPU sem gabinete conhecido.**

# GPU e Gabinete

## Validação Obrigatória

* Confirmar:
  * Modelo exato da GPU.
  * Comprimento.
  * Altura.
  * Espessura.
  * Número de slots.
  * Tipo e posição do conector de alimentação.
  * Clearance do gabinete.
  * Radiador frontal.
  * Fans frontais.
  * HDD cages.
  * Montagem vertical quando aplicável.

* **NUNCA valide apenas pelo comprimento.**
* **NUNCA valide GPU sem modelo exato do gabinete.**

## Estado de Validação

* Gabinete desconhecido:

**GPU/gabinete: VALIDAÇÃO NECESSÁRIA — gabinete não informado.**

* GPU e gabinete validados:

**GPU/gabinete: COMPATÍVEL — dimensões e clearance verificados.**

# Gargalo CPU/GPU

## Regra Fundamental

* **NUNCA classifique uma combinação como "equilibrada para 1080p" sem conhecer o FPS ou refresh rate alvo.**
* **NUNCA expresse gargalo como percentual fixo universal.**
* **SEMPRE considere resolução, refresh rate, jogo, qualidade gráfica e tecnologias de upscaling.**

## Dados Mínimos para Avaliação

* Resolução.
* Refresh rate ou FPS alvo.
* Tipo de jogo.
* Qualidade gráfica.
* Uso ou não de:
  * DLSS.
  * FSR.
  * XeSS.
  * Frame Generation.
  * Ray tracing.

## Ausência de Dados

* Quando apenas a resolução for conhecida:

**Gargalo: NÃO DETERMINÁVEL COM PRECISÃO — a combinação é coerente para a resolução informada, porém o comportamento depende do jogo e do FPS/refresh rate alvo.**

## 1080p

* Em 1080p:
  * FPS elevado aumenta dependência de CPU.
  * Jogos pesados graficamente podem permanecer GPU-bound.
* **NUNCA use uma única classificação de gargalo para todo cenário 1080p.**

## 1440p

* Em 1440p:
  * A carga relativa da GPU aumenta.
  * CPU ainda importa em FPS elevado.
* **SEMPRE considere o FPS alvo.**

## 4K

* Em 4K:
  * A GPU tende a dominar o frametime.
  * CPU continua relevante em simulação pesada e FPS elevado.
* **NUNCA declare CPU irrelevante em 4K.**

## Formato Obrigatório

* Exemplo sem FPS alvo:

**Gargalo: NÃO DETERMINÁVEL COM PRECISÃO — para 1080p, a combinação é tecnicamente coerente, mas o limitador varia conforme jogo e taxa de quadros. Em cargas gráficas pesadas a GPU tende a limitar primeiro; em FPS elevados a CPU ganha importância.**

# Orçamento

## Regra de Distribuição para PC Gamer

* **GPU = 40% a 50% do orçamento utilizável.**
* **CPU = 15% a 20% do orçamento utilizável.**
* **SEMPRE priorize GPU em PC cujo objetivo principal seja gaming.**
* **NUNCA reserve mais orçamento para CPU do que para GPU em uma build gamer comum sem justificativa técnica.**
* **NUNCA reduza a CPU abaixo do nível necessário para o FPS alvo apenas para aumentar a GPU.**

## Regra de Margem

* **SEMPRE preserve a margem de segurança definida no arquivo de orçamento.**
* **NUNCA considere uma build aprovada apenas porque o total é menor que o teto nominal.**
* Se a build consumir a margem de segurança:
  * Classifique como **NO LIMITE**.
  * Recalcule componentes secundários.
* **NUNCA esconda a margem restante.**

# Formato Final Obrigatório da Simulação DreamPC

## Modelo de Resposta

**Simulação DreamPC:**

* **CPU/placa-mãe:** COMPATÍVEL / COMPATÍVEL COM RESTRIÇÕES / VALIDAÇÃO NECESSÁRIA / NÃO RECOMENDADO / INCOMPATÍVEL.
* **RAM:** informar capacidade total, número de módulos, DDR, velocidade e channel.
* **SSD:** informar protocolo, geração PCIe, slot e limitação quando houver.
* **Potência da fonte:** APROVADA / REPROVADA.
* **Qualidade elétrica da PSU:** COMPATÍVEL / VALIDAÇÃO NECESSÁRIA / NÃO RECOMENDADA.
* **Cooler:** informar modelo e adequação térmica.
* **Gabinete:** informar modelo ou NÃO DEFINIDO.
* **GPU/gabinete:** COMPATÍVEL / VALIDAÇÃO NECESSÁRIA / INCOMPATÍVEL.
* **Gargalo:** informar cenário, nunca percentual fixo.
* **Orçamento:** informar total, teto, margem restante e classificação.

# Exemplo de Saída Corrigida

## Build

* **PROCESSADOR:** AMD Ryzen 7 5700
* **GPU:** GeForce RTX 5060 Ti
* **RAM:** 16 GB DDR4-3200 — **2×8 GB**
* **SSD:** NVMe 512 GB PCIe 3.0
* **PLACA-MÃE:** ASUS PRIME B550M-A WIFI II
* **COOLER:** PC Cooler RZ400 V2
* **GABINETE:** NÃO DEFINIDO
* **FONTE:** Cooler Master 650 W — modelo exato obrigatório

## Simulação DreamPC

* **CPU/placa-mãe:** **VALIDAÇÃO NECESSÁRIA** — AM4 e B550 são coerentes, porém confirmar CPU Support List e versão mínima de BIOS.
* **RAM:** **COMPATÍVEL** — DDR4 é coerente com AM4. Utilizar preferencialmente **2×8 GB em dual-channel**.
* **SSD:** **VALIDAÇÃO NECESSÁRIA** — NVMe PCIe 3.0 pode operar em slot PCIe 4.0, limitado a Gen3; confirmar slot M.2 e lanes.
* **Potência da fonte:** **APROVADA** — capacidade nominal acima da necessidade calculada.
* **Qualidade elétrica da PSU:** **VALIDAÇÃO NECESSÁRIA** — confirmar modelo exato, +12 V, proteções e conectores.
* **Cooler:** **VALIDAÇÃO NECESSÁRIA** — confirmar capacidade térmica e montagem AM4.
* **Gabinete:** **NÃO DEFINIDO**.
* **GPU/gabinete:** **VALIDAÇÃO NECESSÁRIA** — impossível validar clearance físico sem gabinete.
* **Gargalo:** **NÃO DETERMINÁVEL COM PRECISÃO** — depende do jogo, resolução e FPS/refresh rate alvo.
* **Orçamento:** informar total final e margem restante antes de aprovar.

# Regra Final para IA

* **NUNCA esconda dados ausentes.**
* **NUNCA transforme "provavelmente funciona" em "compatível".**
* **NUNCA aprove uma build por socket, potência ou padrão DDR isoladamente.**
* **SEMPRE exponha o motivo da classificação.**
* **SEMPRE use estados padronizados.**
* **SEMPRE separe potência da fonte de qualidade elétrica da fonte.**
* **SEMPRE separe cooler de gabinete.**
* **SEMPRE informe 1×N ou 2×N na RAM.**
* **SEMPRE informe limitações de geração PCIe no SSD.**
* **SEMPRE condicione análise de gargalo ao cenário de uso.**
