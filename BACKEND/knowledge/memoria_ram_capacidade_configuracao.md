# Capacidade e Configuração de Memória RAM para PCs

## Regra Fundamental

* **SEMPRE escolha capacidade de RAM conforme o uso real do computador.**
* **NUNCA escolha RAM apenas pela frequência.**
* **SEMPRE informe capacidade total e configuração dos módulos.**
* **NUNCA escreva somente "16 GB" sem indicar 1×16 GB ou 2×8 GB quando possível.**

# Configurações Preferenciais

## 8 GB

* Adequado apenas para:
  * Uso básico.
  * Sistemas muito econômicos.
* Para gaming moderno:
  * **NÃO RECOMENDADO como alvo principal.**
* **NUNCA utilizar 8 GB como padrão de PC gamer intermediário.**

## 16 GB

* Mínimo funcional recomendado para muitos PCs gamer atuais.
* Configuração preferencial:
  * **2×8 GB**.
* **SEMPRE priorize dual-channel.**
* **NUNCA prefira 1×16 GB quando 2×8 GB equivalente estiver disponível e o objetivo for desempenho imediato.**

## 32 GB

* Recomendado para:
  * Gaming moderno com multitarefa.
  * Streaming.
  * Criação de conteúdo moderada.
  * Jogos pesados e mods.
* Configuração preferencial:
  * **2×16 GB**.
* **PREFIRA 2 módulos em vez de 4 quando frequência alta e estabilidade forem prioridades.**

## 64 GB

* Indicado para:
  * Workstations.
  * Máquinas virtuais.
  * Edição pesada.
  * Desenvolvimento pesado.
  * Simulações.
* Configuração comum:
  * **2×32 GB**.
* **SEMPRE validar IMC e QVL em frequências elevadas.**

## 128 GB ou Mais

* Uso profissional/específico.
* **SEMPRE validar limite máximo da placa-mãe e CPU.**
* **NUNCA assumir que todos os slots aceitam qualquer densidade.**

# Dual-Channel

* Dois canais aumentam largura de banda disponível.
* Configurações comuns:
  * 2×8 GB.
  * 2×16 GB.
  * 2×32 GB.
* **SEMPRE priorizar A2 + B2 em placas de quatro slots, salvo manual em contrário.**
* **NUNCA confundir dual-rank com dual-channel.**

# Single-Channel

* Um único módulo pode reduzir largura de banda.
* Impacto pode ser maior em:
  * iGPU.
  * Jogos CPU-bound.
  * Workloads dependentes de memória.
* **NUNCA recomendar single-channel como configuração final de gamer intermediário quando houver alternativa equivalente.**

# 2 DIMMs vs 4 DIMMs

## 2 DIMMs

* Menor carga elétrica no IMC.
* Melhor margem para frequências altas.
* **PREFERENCIAL para DDR5 rápida.**

## 4 DIMMs

* Maior capacidade.
* Maior carga elétrica.
* Pode exigir:
  * Frequência menor.
  * Timings mais relaxados.
* **NUNCA prometer XMP/EXPO máximo com 4 DIMMs sem validação.**

# DDR4

* Capacidades comuns:
  * 8 GB.
  * 16 GB.
  * 32 GB por módulo.
* Frequências típicas:
  * 2666.
  * 2933.
  * 3200.
  * 3600 MT/s.
* **SEMPRE validar IMC e placa-mãe.**

# DDR5

* Capacidades comuns por módulo são geralmente maiores.
* Frequências elevadas dependem fortemente de:
  * IMC.
  * BIOS.
  * Número de DIMMs.
* **PREFIRA 2 módulos para desempenho e estabilidade.**

# Gaming

## Entrada

* **16 GB** normalmente é o mínimo funcional desejável.
* Preferir:
  * 2×8 GB.

## Intermediário

* 16 GB ainda pode funcionar.
* **32 GB deve ser priorizado quando o orçamento permitir.**

## Alto Desempenho

* **32 GB é recomendação preferencial.**
* 64 GB somente quando houver motivo real.

# Produtividade

## Programação

* 16 GB:
  * Projetos leves.
* 32 GB:
  * IDE pesada, containers, multitarefa.
* 64 GB+:
  * VMs, compilação pesada, datasets grandes.

## Edição de Vídeo

* 32 GB:
  * Recomendável para fluxos moderados.
* 64 GB+:
  * Projetos grandes, 4K/8K, efeitos pesados.

## Modelagem/Render

* **SEMPRE dimensionar conforme projeto.**
* RAM insuficiente pode causar uso intensivo de armazenamento.

# iGPU

* iGPU utiliza RAM do sistema.
* **SEMPRE priorizar dual-channel.**
* **NUNCA recomendar single-channel para APU gamer quando dual-channel couber no orçamento.**

# Capacidade Máxima

* Verificar:
  * Limite da CPU.
  * Limite da placa-mãe.
  * Capacidade por slot.
* **SEMPRE usar o menor limite entre os componentes.**

# Mistura de Kits

* **EVITE misturar kits diferentes.**
* Mesma marca/modelo não garante chips idênticos entre revisões.
* **SEMPRE prefira kit vendido em conjunto.**

# Upgrade Futuro

* 2×8 GB ocupa dois slots.
* Em placa de quatro slots, ainda existe possibilidade de expansão.
* Porém adicionar outro kit pode reduzir estabilidade.
* **NUNCA prometer que adicionar outro kit idêntico manterá XMP/EXPO.**

# Estados

## RECOMENDADO

* Capacidade suficiente.
* Dual-channel.
* Número de DIMMs adequado.

## COMPATÍVEL

* Funciona, mas não é necessariamente ideal.

## COMPATÍVEL COM RESTRIÇÕES

* Quatro DIMMs.
* Frequência possivelmente reduzida.
* Capacidade assimétrica.

## NÃO RECOMENDADO

* 8 GB em gamer moderno.
* Single-channel em build intermediária quando dual-channel é viável.

# Matriz de Uso

| Uso | Capacidade sugerida |
|---|---:|
| Uso básico | **8–16 GB** |
| Gaming entrada | **16 GB** |
| Gaming intermediário | **16–32 GB** |
| Gaming high-end | **32 GB** |
| Streaming + gaming | **32 GB** |
| Produtividade pesada | **32–64 GB** |
| Workstation/VMs | **64 GB ou mais conforme necessidade** |

# Regra de Decisão para IA

* **1. Identifique uso.**
* **2. Identifique plataforma DDR4/DDR5.**
* **3. Defina capacidade mínima.**
* **4. Prefira dois módulos.**
* **5. Confirme slots.**
* **6. Confirme IMC.**
* **7. Confirme limite máximo.**
* **8. Confirme XMP/EXPO quando aplicável.**
* **9. Classifique.**

# Formato Obrigatório

**RAM: 16 GB DDR4-3200 — 2×8 GB — dual-channel — RECOMENDADO para gaming de entrada/intermediário.**

ou

**RAM: 16 GB DDR4-3200 — 1×16 GB — COMPATÍVEL, porém NÃO PREFERENCIAL para gaming devido ao single-channel.**

# Regra Final

* **SEMPRE informe 1×N ou 2×N.**
* **SEMPRE priorize dual-channel.**
* **NUNCA escolha 4 DIMMs sem considerar carga no IMC.**
* **NUNCA dimensione RAM apenas por frequência.**
