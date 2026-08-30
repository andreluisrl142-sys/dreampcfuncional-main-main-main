# Adequação Térmica de VRM: AM4, AM5, LGA1200 e LGA1700

## Regra Fundamental

* **SOQUETE E CHIPSET NÃO DETERMINAM SOZINHOS A ADEQUAÇÃO TÉRMICA DO VRM.**
* **SEMPRE avalie o modelo exato da placa-mãe.**
* **SEMPRE considere a potência sustentada real da CPU, e não apenas TDP/PBP.**
* **SEMPRE considere dissipador de VRM, projeto elétrico, airflow e limites de potência da BIOS.**
* **NUNCA conclua que uma placa é adequada apenas porque a CPU aparece na CPU Support List.**
* **NUNCA conclua que uma placa é inadequada apenas por utilizar chipset de entrada.**
* **A classificação deste arquivo é CONSERVADORA e serve para triagem do RAG; testes térmicos independentes do modelo/revisão exatos têm prioridade.**

# Faixas de Carga Sustentada

| Faixa | Potência sustentada aproximada | Interpretação |
|---|---:|---|
| **T1** | **até 90 W** | Baixa a moderada |
| **T2** | **90–140 W** | Moderada |
| **T3** | **140–200 W** | Alta |
| **T4** | **acima de 200 W** | Muito alta |

* **Estas faixas NÃO equivalem a TDP.**
* Uma CPU anunciada como 65 W pode ultrapassar 100 W em turbo.
* **SEMPRE use Package Power/PPT/Maximum Turbo Power quando disponível.**

# Estados de Adequação

* **ADEQUADA:** margem coerente para a faixa de carga.
* **ADEQUADA COM AIRFLOW:** exige fluxo de ar razoável sobre o VRM.
* **ADEQUADA COM LIMITES DE POTÊNCIA:** funcionamento recomendado com limites conservadores.
* **VALIDAÇÃO NECESSÁRIA:** faltam testes térmicos/revisão exata.
* **NÃO RECOMENDADA PARA CARGA SUSTENTADA:** pode funcionar em cargas leves/jogos, mas não é preferencial para all-core prolongado.

# AM4 — 8 Modelos

| Placa-mãe | Classe térmica conservadora | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|
| **MSI A520M-A PRO** | Básica | ADEQUADA | AIRFLOW/VALIDAR | NÃO RECOMENDADA | NÃO RECOMENDADA |
| **ASUS PRIME A520M-A II** | Básica+ | ADEQUADA | AIRFLOW | VALIDAR | NÃO RECOMENDADA |
| **Gigabyte B450M DS3H V2** | Básica+ | ADEQUADA | AIRFLOW | VALIDAR | NÃO RECOMENDADA |
| **MSI B450M PRO-VDH MAX** | Básica+ | ADEQUADA | AIRFLOW | VALIDAR | NÃO RECOMENDADA |
| **ASUS PRIME B550M-A WIFI II** | Intermediária | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR | NÃO PREFERENCIAL |
| **MSI B550M PRO-VDH WIFI** | Intermediária | ADEQUADA | ADEQUADA | AIRFLOW | VALIDAR |
| **ASUS TUF GAMING B550-PLUS** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR |
| **MSI MAG B550 TOMAHAWK** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | ADEQUADA COM AIRFLOW |

## Regras AM4

* **A520/B450 de entrada:** priorizar Ryzen 3/Ryzen 5 e Ryzen 7 moderados.
* **B550 intermediária:** boa faixa para Ryzen 5/Ryzen 7.
* **B550 forte:** preferível para Ryzen 7/Ryzen 9 de alta carga.
* **SEMPRE validar BIOS nas combinações com CPUs lançadas depois da placa.**

# AM5 — 8 Modelos

| Placa-mãe | Classe térmica conservadora | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|
| **MSI PRO A620M-E** | Básica | ADEQUADA | AIRFLOW/LIMITES | NÃO RECOMENDADA | NÃO RECOMENDADA |
| **ASUS PRIME A620M-A** | Básica+ | ADEQUADA | AIRFLOW | VALIDAR | NÃO RECOMENDADA |
| **ASRock A620M Pro RS** | Intermediária de entrada | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR | NÃO PREFERENCIAL |
| **MSI PRO B650M-A WIFI** | Intermediária/Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR |
| **ASUS TUF GAMING B650-PLUS WIFI** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW |
| **MSI MAG B650 TOMAHAWK WIFI** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | ADEQUADA |
| **Gigabyte B650 AORUS ELITE AX** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR |
| **ASUS ROG STRIX X670E-E GAMING WIFI** | Muito forte | ADEQUADA | ADEQUADA | ADEQUADA | ADEQUADA |

## Regras AM5

* **A620 básica NÃO deve ser aprovada automaticamente para Ryzen 9 apenas porque o socket é AM5.**
* **B650 com VRM dissipado é preferível para Ryzen 7/9.**
* **X670E forte é indicada quando carga sustentada, expansão ou CPU high-end justificarem o custo.**

# LGA1200 — 8 Modelos

| Placa-mãe | Classe térmica conservadora | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|
| **ASUS PRIME H410M-E** | Básica | ADEQUADA | AIRFLOW/LIMITES | NÃO RECOMENDADA | NÃO RECOMENDADA |
| **Gigabyte H410M H V3** | Básica | ADEQUADA | VALIDAR/AIRFLOW | NÃO RECOMENDADA | NÃO RECOMENDADA |
| **MSI H510M-A PRO** | Básica | ADEQUADA | AIRFLOW/LIMITES | NÃO RECOMENDADA | NÃO RECOMENDADA |
| **ASUS PRIME B560M-A** | Intermediária | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR | NÃO PREFERENCIAL |
| **MSI B560M PRO-VDH WIFI** | Intermediária | ADEQUADA | ADEQUADA | AIRFLOW | VALIDAR |
| **Gigabyte B560M AORUS PRO AX** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR |
| **ASUS TUF GAMING Z590-PLUS WIFI** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW |
| **MSI MPG Z590 GAMING EDGE WIFI** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW |

## Regras LGA1200

* H410/H510 simples são mais apropriadas para CPUs de carga baixa/moderada.
* Para Core i7/i9 em carga prolongada, **PREFIRA B560/Z590 com VRM robusto e dissipado.**
* **SEMPRE valide suporte de geração e BIOS.**

# LGA1700 — 8 Modelos

| Placa-mãe | Classe térmica conservadora | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|
| **MSI PRO H610M-G DDR4** | Básica | ADEQUADA | AIRFLOW/LIMITES | NÃO PREFERENCIAL | NÃO RECOMENDADA |
| **ASUS PRIME H610M-E D4** | Básica | ADEQUADA | AIRFLOW/LIMITES | NÃO PREFERENCIAL | NÃO RECOMENDADA |
| **Gigabyte B660M DS3H DDR4** | Intermediária de entrada | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR | NÃO PREFERENCIAL |
| **ASRock B660M Pro RS** | Intermediária | ADEQUADA | ADEQUADA | AIRFLOW | VALIDAR |
| **MSI PRO B760M-A WIFI DDR4** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR |
| **ASUS TUF GAMING B760-PLUS WIFI D4** | Forte | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW |
| **MSI MAG B760M MORTAR WIFI DDR4** | Muito forte para B760 | ADEQUADA | ADEQUADA | ADEQUADA | AIRFLOW/VALIDAR |
| **MSI MAG Z790 TOMAHAWK WIFI** | Muito forte | ADEQUADA | ADEQUADA | ADEQUADA | ADEQUADA |

# Caso: Intel Core i5-14400F + MSI PRO H610M-G DDR4

* O Core i5-14400F possui:
  * **Processor Base Power: 65 W**
  * **Maximum Turbo Power: 148 W**
* Portanto ele NÃO deve ser analisado como uma CPU de apenas 65 W.

## Gaming

* O consumo real geralmente fica abaixo de um workload all-core sintético/contínuo.
* **Classificação conservadora: ADEQUADA COM AIRFLOW E BIOS VALIDADA.**
* Uma fan traseira e entrada frontal adequada melhoram a margem.

## Renderização / Encode / Compilação / Stress Prolongado

* A CPU pode se aproximar da faixa T3.
* **Classificação: NÃO PREFERENCIAL / VALIDAR TEMPERATURA DO VRM E LIMITES DE POTÊNCIA.**
* Se a diferença de preço for pequena:
  * **PREFIRA B760 com dissipador de VRM mais robusto.**

## Regra

* **H610 + i5-14400F NÃO é automaticamente incompatível.**
* **H610 + i5-14400F também NÃO deve receber aprovação térmica automática.**

# Air Cooler vs AIO

## Air Cooler Tower

* Pode gerar algum fluxo na região do VRM.

## Top-Down

* Pode ventilar diretamente VRM/RAM.

## AIO

* Remove o grande conjunto de fan/heatsink da região do socket.
* Pode diminuir fluxo incidental no VRM.
* **NUNCA considere AIO como resfriamento do VRM.**
* **SEMPRE garanta airflow de gabinete.**

# BIOS e Limites de Potência

* Em Intel, verificar:
  * PBP.
  * MTP.
  * PL1/PL2 quando expostos.
* Em AMD, verificar:
  * PPT.
  * TDC.
  * EDC.
  * PBO quando utilizado.
* **NUNCA liberar potência agressivamente em placa básica sem validação térmica.**

# Regras para RAG

* **SEMPRE identificar CPU exata.**
* **SEMPRE identificar placa-mãe exata e revisão.**
* **SEMPRE diferenciar gaming de all-core prolongado.**
* **SEMPRE procurar dissipação de VRM e testes térmicos.**
* **NUNCA use apenas chipset.**
* **NUNCA use apenas socket.**
* **NUNCA use apenas TDP/PBP.**
* **SEMPRE considerar airflow.**
* **TESTE TÉRMICO INDEPENDENTE DO MODELO EXATO TEM PRIORIDADE SOBRE CLASSIFICAÇÃO GENÉRICA.**

# Formato Obrigatório

**VRM/CPU: ADEQUADA COM AIRFLOW — a placa suporta a CPU, mas a carga turbo exige cautela. Para gaming é uma combinação plausível; para carga all-core prolongada, validar temperaturas e limites de potência.**
