# Airflow de Gabinete e Ventoinhas: Pressão, Fluxo, Direção e Refrigeração

## Regra Fundamental

* **SEMPRE planeje o caminho do ar dentro do gabinete.**
* **NUNCA adicione ventoinhas sem definir direção de entrada e exaustão.**
* **SEMPRE preserve entrada de ar frio e saída de ar quente.**
* **NUNCA bloqueie entradas ou exaustões críticas.**
* **SEMPRE considere filtros, radiadores, GPU e air cooler como resistências ao fluxo.**

# Conceitos Fundamentais

## Airflow

* Volume de ar movimentado.
* Frequentemente expresso em CFM.
* **NUNCA use CFM isoladamente para fans atrás de filtros ou radiadores.**



## Pressão Estática


* Capacidade da ventoinha de vencer resistência.
* Frequentemente expressa em mmH₂O.
* Importante em:
  * Radiadores.
  * Filtros densos.
  * Heatsinks.
  * Frontais restritivas.
* **SEMPRE priorize pressão estática quando houver alta restrição.**

# Direção do Ar

## Entrada

* Fans puxam ar externo para dentro.
* Locais comuns:
  * Frontal.
  * Inferior.
  * Lateral.

## Exaustão

* Fans expulsam ar quente.
* Locais comuns:
  * Traseira.
  * Superior.

## Configuração Convencional

* Frontal/inferior: entrada.
* Traseira/superior: exaustão.
* **NUNCA trate esta configuração como obrigatória em todos os gabinetes; layouts panorâmicos e invertidos podem exigir outra estratégia.**

# Pressão Positiva

* Entrada de ar filtrado maior que exaustão.
* Pode reduzir entrada de poeira por frestas.
* **PREFIRA leve pressão positiva em ambientes com poeira.**
* **NUNCA crie pressão positiva extrema prejudicando renovação de ar.**

# Pressão Negativa

* Exaustão maior que entrada.
* Pode puxar ar por frestas não filtradas.
* Pode favorecer remoção rápida de calor em alguns layouts.
* **NUNCA use pressão negativa forte sem considerar poeira.**

# Pressão Neutra

* Entrada e exaustão semelhantes.
* Pode funcionar muito bem em gabinetes bem ventilados.
* **SEMPRE avaliar restrições reais, não apenas quantidade de fans.**

# Quantidade de Fans

## Configuração Mínima Recomendada

* Para PC gamer:
  * Pelo menos uma entrada.
  * Pelo menos uma exaustão.
* **PREFIRA múltiplas entradas frontais em GPUs de alto consumo.**

## Três Fans

* Exemplo:
  * 2 frontais de entrada.
  * 1 traseira de exaustão.

## Quatro ou Mais

* Pode permitir:
  * 2–3 entradas.
  * 1 traseira.
  * 1–3 superiores.
* **NUNCA suponha que mais fans sempre reduzem temperatura.**
* Fluxos conflitantes podem piorar desempenho.

# Tamanho de Fans

## 120 mm

* Muito comum.
* Boa disponibilidade.
* Bom equilíbrio entre pressão e fluxo.

## 140 mm

* Maior área.
* Pode mover volume semelhante com RPM menor.
* **SEMPRE confirmar suporte do gabinete.**

## 200 mm

* Grande fluxo em baixa rotação.
* Menos comum.
* **NUNCA assumir alta pressão estática.**

# Orientação Física da Fan

* A maioria sopra ar do lado aberto da moldura para o lado com estruturas de suporte do motor.
* **SEMPRE confirmar setas de direção quando disponíveis.**
* **NUNCA instalar todas as fans como entrada ou todas como exaustão sem projeto específico.**

# Airflow da GPU

* GPUs axiais normalmente puxam ar do gabinete.
* Parte do calor retorna ao interior.
* **SEMPRE fornecer ar fresco à região da GPU.**
* **PREFIRA entradas inferiores em gabinetes que as suportem adequadamente.**
* **NUNCA bloquear as fans da GPU com cabos.**

# GPU Blower

* Pode expulsar mais ar diretamente pela traseira.
* Ainda precisa de entrada de ar.
* **NUNCA assumir que blower elimina necessidade de airflow do gabinete.**

# Air Cooler de CPU

* Torre normalmente deve soprar na direção da exaustão traseira.
* **SEMPRE alinhar o fluxo do cooler ao fluxo principal do gabinete quando possível.**
* **NUNCA orientar o cooler contra a exaustão sem motivo técnico.**

# Radiadores

## Radiador Frontal como Entrada

* Pode fornecer ar externo mais frio ao radiador.
* Aumenta temperatura do ar interno após atravessar o radiador.
* Pode elevar temperatura da GPU.

## Radiador Superior como Exaustão

* Remove calor diretamente para fora.
* Pode receber ar interno mais quente.
* **SEMPRE considerar equilíbrio CPU × GPU.**

## Regra

* **NUNCA decidir posição do radiador apenas por estética.**
* **SEMPRE considerar espaço físico e fluxo total.**

# Filtros de Poeira

* Aumentam resistência ao fluxo.
* **SEMPRE manter filtros limpos.**
* **SEMPRE considerar fans de boa pressão estática em entradas filtradas.**
* **NUNCA operar com filtro completamente obstruído.**

# Painel Frontal Fechado

* Pode limitar entrada.
* Pequenas aberturas laterais podem criar alta restrição.
* **SEMPRE verificar testes térmicos quando o gabinete possuir frente fechada.**
* **NUNCA inferir bom airflow apenas pela presença de três fans RGB.**

# Frente Mesh

* Pode reduzir restrição.
* Normalmente favorece GPU e CPU.
* **SEMPRE considerar densidade do filtro e geometria do mesh.**
* **NUNCA assumir que todo mesh possui mesma permeabilidade.**

# Gabinetes Panorâmicos

* Podem utilizar:
  * Entrada lateral.
  * Entrada inferior.
  * Exaustão superior.
  * Exaustão traseira.
* **SEMPRE planejar fluxo específico do layout.**
* **NUNCA aplicar automaticamente a regra "frente entra" quando não existe frontal ventilada.**

# Temperatura do Ar Ambiente

* Temperatura interna depende da temperatura ambiente.
* **NUNCA comparar temperaturas de builds sem considerar ambiente.**
* A mesma build pode operar mais quente em clima mais quente.

# Delta T

* Útil comparar:
  * Temperatura do componente − temperatura ambiente.
* **SEMPRE considerar delta quando comparando testes realizados em ambientes diferentes.**

# Curva de Ventoinha

* Pode ser ajustada por:
  * CPU.
  * GPU.
  * Sensor de placa.
* **SEMPRE evitar curva agressiva desnecessária em idle.**
* **SEMPRE aumentar rotação conforme carga térmica.**
* **NUNCA fixar 100% permanentemente sem necessidade.**

# PWM e DC

## PWM

* Normalmente 4 pinos.
* Permite controle por duty cycle.

## DC

* Normalmente 3 pinos.
* Controle por tensão.
* **SEMPRE configurar modo correto no header.**
* **NUNCA assumir que toda fan de 3 pinos suporta controle PWM.**

# Headers da Placa-Mãe

* Possuem limite de corrente.
* **SEMPRE verificar corrente máxima por header.**
* **NUNCA conectar múltiplas fans em splitter ultrapassando o limite.**

# Hubs

## Hub PWM

* Pode alimentar várias fans.
* Pode utilizar SATA para potência.
* **SEMPRE verificar limite total do hub.**

## Hub ARGB

* Controla iluminação.
* **NUNCA confundir alimentação da fan com iluminação RGB/ARGB.**

# RGB e ARGB

* RGB: normalmente 12 V, 4 pinos.
* ARGB: normalmente 5 V, 3 pinos.
* **NUNCA conectar ARGB 5 V em RGB 12 V.**

# Ruído

* Mais RPM normalmente aumenta ruído.
* Turbulência também aumenta ruído.
* **SEMPRE equilibrar temperatura e acústica.**
* **NUNCA otimizar apenas para menor temperatura ignorando ruído quando o usuário priorizar silêncio.**

# Cabos

* Cabos podem bloquear fluxo.
* **SEMPRE organizar cabos fora do caminho principal do ar.**
* **NUNCA deixar cabos tocando fans.**

# HDD Cages

* Podem bloquear entrada frontal.
* **SEMPRE considerar remoção quando não necessários e permitidos.**
* **NUNCA remover estrutura essencial do gabinete.**

# Fonte

* PSU normalmente possui caminho de ar próprio.
* Em gabinete com entrada inferior filtrada:
  * Preferir fan da PSU voltada para entrada externa quando previsto.
* **NUNCA obstruir entrada da PSU.**

# Diagnóstico por Temperatura

## CPU Quente + GPU Normal

* Verificar:
  * Cooler.
  * Pasta térmica.
  * Pressão de montagem.
  * Exaustão superior/traseira.

## GPU Quente + CPU Normal

* Verificar:
  * Entrada frontal/inferior.
  * Espaço sob GPU.
  * Painel frontal.
  * Curva de fans.

## CPU e GPU Quentes

* Forte indicação de:
  * Airflow geral insuficiente.
  * Ambiente quente.
  * Filtros obstruídos.
  * Fans invertidas.
* **NUNCA culpar automaticamente apenas um componente.**

# Matriz de Airflow

| Situação | Resultado |
|---|---|
| 2 entradas + 1 exaustão em gabinete mesh | **NORMALMENTE ADEQUADO** |
| 3 fans frontais atrás de painel fechado restritivo | **VALIDAR TERMALMENTE** |
| Todas as fans como entrada | **NÃO RECOMENDADO** |
| Todas como exaustão | **NÃO RECOMENDADO** |
| GPU sem espaço para entrada de ar | **NÃO RECOMENDADO** |
| Fan bloqueada por cabo | **CORRIGIR IMEDIATAMENTE** |
| Filtro totalmente obstruído | **RISCO TÉRMICO** |

# Regra de Decisão para IA

* **1. Identifique o gabinete exato.**
* **2. Identifique posições suportadas para fans.**
* **3. Identifique fans instaladas.**
* **4. Determine entrada/exaustão.**
* **5. Verifique filtros e restrições.**
* **6. Verifique GPU.**
* **7. Verifique cooler/radiador.**
* **8. Verifique PSU.**
* **9. Verifique cabos e cages.**
* **10. Classifique o airflow.**

# Estados

## ADEQUADO

* Fluxo claro.
* Entrada suficiente.
* Exaustão suficiente.
* Sem obstrução crítica.

## ADEQUADO COM RESTRIÇÕES

* Fluxo funcional, mas:
  * Painel restritivo.
  * Poucas fans.
  * Radiador aquece ar interno.

## VALIDAÇÃO NECESSÁRIA

* Gabinete ou fans não identificados.
* Direção das fans desconhecida.

## NÃO RECOMENDADO

* Fluxo conflitante.
* GPU sem entrada adequada.
* Painel altamente restritivo com hardware de alto consumo.

# Regra Final

* **SEMPRE crie um caminho de ar coerente.**
* **SEMPRE mantenha filtros limpos.**
* **SEMPRE valide direção real das fans.**
* **NUNCA escolha quantidade de fans apenas por estética.**
* **NUNCA ignore pressão estática em radiadores e filtros.**
