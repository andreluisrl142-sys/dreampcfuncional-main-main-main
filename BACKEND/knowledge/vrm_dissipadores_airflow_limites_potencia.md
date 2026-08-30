# VRM, Dissipadores, Airflow e Limites de Potência

## Regra Fundamental

* **O COOLER DA CPU NÃO É O COOLER DO VRM.**
* **SEMPRE analise o resfriamento do VRM separadamente.**
* **NUNCA conclua que uma CPU está segura apenas porque sua temperatura está baixa.**
* **NUNCA conclua que AIO melhora automaticamente a temperatura do VRM.**

# O que é VRM

* VRM = Voltage Regulator Module.
* Regula a energia entregue à CPU.
* É composto por:
  * Controlador PWM.
  * MOSFETs/power stages.
  * Chokes/indutores.
  * Capacitores.

# Geração de Calor

* Maior corrente pode gerar maior dissipação térmica.
* Eficiência dos power stages influencia calor.
* **NUNCA compare VRMs apenas pelo número de fases.**

# Fases

* Mais fases podem distribuir corrente.
* Porém também importam:
  * Qualidade dos power stages.
  * Controlador.
  * Duplicadores/paralelismo.
  * PCB.
  * Dissipadores.
* **NUNCA declare um VRM superior apenas por possuir mais fases.**

# Dissipador de VRM

## Função

* Retira calor dos componentes de potência.
* Eficiência depende de:
  * Massa.
  * Área.
  * Geometria.
  * Thermal pad.
  * Contato.
  * Fluxo de ar.

## Regra

* **Dissipador decorativo pequeno NÃO equivale a dissipador de alta massa.**
* **SEMPRE considere área e ventilação.**

# Thermal Pads

* Fazem interface térmica entre componentes e dissipador.
* Condutividade e espessura importam.
* **NUNCA altere espessura do pad sem conhecimento técnico.**

# Airflow do Gabinete

## Entrada Frontal

* Fornece ar mais frio à placa-mãe.

## Exaustão Traseira

* Ajuda a retirar calor próximo ao socket e VRM.

## Exaustão Superior

* Pode ajudar sob alta carga.

## Regra

* **SEMPRE mantenha caminho coerente de entrada e exaustão.**
* **NUNCA use gabinete muito restritivo com CPU de alto consumo sem validar temperaturas.**

# Air Cooler Tower

* Pode movimentar ar próximo ao VRM dependendo da orientação.
* Parte do fluxo pode atingir os dissipadores.

# Cooler Top-Down

* Sopra em direção à placa-mãe.
* Pode ajudar diretamente:
  * VRM.
  * RAM.
  * componentes próximos ao socket.

# AIO

* Retira a principal fan da região do socket.
* Pode reduzir fluxo incidental sobre VRM.
* **SEMPRE use fans de gabinete adequadas.**
* **NUNCA trate water cooler como solução direta para VRM.**

# Intel: PBP, MTP e Limites

* Processor Base Power não representa necessariamente consumo turbo máximo.
* Maximum Turbo Power pode ser muito maior.
* PL1/PL2 podem alterar comportamento conforme BIOS.
* **SEMPRE dimensione VRM pela carga que a placa realmente permite.**

# AMD: PPT, TDC e EDC

* PPT relaciona-se ao limite de potência do pacote.
* TDC e EDC relacionam-se à corrente.
* PBO pode elevar demanda.
* **SEMPRE avaliar configurações reais da BIOS.**

# BIOS com Potência Liberada

* Algumas placas podem aplicar limites mais agressivos que o padrão.
* Isso aumenta:
  * Consumo.
  * Temperatura da CPU.
  * Temperatura do VRM.
* **NUNCA habilite perfis ilimitados em placa básica sem testes.**

# Undervolt

* Pode reduzir:
  * Consumo.
  * Temperatura da CPU.
  * Carga do VRM.
* **NUNCA garanta estabilidade de undervolt sem teste.**

# Power Limit Conservador

* Pode permitir uso seguro de CPU mais forte em placa simples.
* Pode reduzir desempenho all-core.
* Gaming pode ser menos afetado.
* **SEMPRE informe essa restrição ao usuário.**

# Carga Curta vs Sustentada

## Carga Curta

* Boost de curta duração.
* VRM absorve pico sem atingir equilíbrio térmico.

## Carga Sustentada

* Render.
* Encode.
* Compilação.
* Simulação.
* Stress test.
* Pode aquecer o VRM continuamente.

## Regra

* **SEMPRE diferencie pico elétrico de carga sustentada.**

# Gaming

* Jogos raramente saturam todos os núcleos continuamente.
* Porém jogos CPU-heavy podem elevar consumo.
* **NUNCA use "é só para jogos" para justificar VRM claramente inadequado.**

# Sensores

* Algumas placas possuem sensor VRM/MOS.
* Outras não expõem leitura.
* **A ausência de sensor NÃO significa temperatura baixa.**

# Faixas Conservadoras para Triagem

| Carga sustentada da CPU | Exigência mínima recomendada |
|---:|---|
| Até **90 W** | VRM básico de qualidade adequada |
| **90–140 W** | Dissipador real + airflow |
| **140–200 W** | VRM intermediário/forte |
| Acima de **200 W** | VRM forte + testes confiáveis |

# Fatores que Reduzem Margem

* Gabinete fechado.
* Temperatura ambiente elevada.
* AIO sem fans próximas ao VRM.
* Power limits liberados.
* PBO agressivo.
* Overclock.
* Carga all-core contínua.

# Fatores que Aumentam Margem

* Gabinete mesh.
* Exaustão traseira eficiente.
* Dissipadores de alta massa.
* Air cooler com fluxo próximo ao VRM.
* Power limits coerentes.
* Undervolt estável.

# Regra Final

* **SEMPRE analisar corrente, eficiência, dissipador, airflow e duração da carga.**
* **NUNCA usar número de fases isoladamente.**
* **NUNCA usar temperatura da CPU como proxy da temperatura do VRM.**
