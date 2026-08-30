# Compatibilidade entre Fonte de Alimentação e Gabinete

## Regra Fundamental

* **SEMPRE confirme o formato físico exato da fonte e o formato suportado pelo gabinete.**
* **NUNCA escolha uma PSU apenas pela potência nominal.**
* **NUNCA assuma que toda fonte ATX cabe em todo gabinete ATX.**
* **SEMPRE valide comprimento, largura, altura, cabos e interferências internas.**

# Formatos Comuns de Fonte

## ATX

* Formato mais comum em desktops.
* A profundidade pode variar significativamente entre modelos.
* **SEMPRE confirme o comprimento real da PSU.**
* **NUNCA use apenas a palavra "ATX" para concluir compatibilidade completa.**

## SFX

* Formato compacto.
* Comum em sistemas Mini-ITX e SFF.
* Pode exigir adaptador/bracket para gabinetes ATX.
* **SEMPRE confirme se o gabinete inclui ou suporta o adaptador necessário.**

## SFX-L

* Variante mais longa de SFX.
* Pode oferecer fan maior e maior capacidade térmica.
* **NUNCA trate SFX-L como fisicamente idêntica a SFX.**
* **SEMPRE valide comprimento máximo permitido.**

# Regra de Comprimento

* A potência da PSU não determina o comprimento físico.
* Fontes de 750 W, 850 W ou 1000 W podem possuir comprimentos diferentes.
* **SEMPRE use a medida real do modelo exato.**

## Fórmula

**Folga da PSU = comprimento máximo suportado pelo gabinete − comprimento real da fonte**

* Folga positiva: possível compatibilidade.
* Folga zero: **NÃO RECOMENDADO** sem validar cabos.
* Folga negativa: **INCOMPATÍVEL**.

# Cabos e Espaço de Manobra

* Fontes modulares exigem espaço para:
  * Conectores.
  * Curvatura dos cabos.
  * Organização.
* **SEMPRE reserve espaço adicional atrás da PSU modular.**
* **NUNCA pressione conectores modulares contra HDD cages ou painel traseiro.**

# HDD Cage

* Cages de HDD podem reduzir espaço para PSU.
* Alguns gabinetes permitem:
  * Remoção.
  * Reposicionamento.
* **SEMPRE valide a configuração real do cage.**
* **NUNCA remova cage estrutural sem confirmação do fabricante.**

# Fonte Não Modular

* Cabos fixos ocupam volume adicional.
* **SEMPRE considere o espaço necessário para armazenar cabos não utilizados.**
* **NUNCA obstrua entrada de ar da PSU com cabos acumulados.**

# Ventilação da Fonte

* A PSU precisa de fluxo de ar adequado.
* Em gabinete com entrada inferior filtrada:
  * Normalmente a fan da PSU pode ficar voltada para baixo quando previsto pelo fabricante.
* **NUNCA coloque a entrada da PSU contra superfície sólida sem ventilação.**
* **NUNCA instale gabinete diretamente sobre carpete bloqueando a entrada inferior.**

# Fonte em Câmara Dupla

* Gabinetes panorâmicos podem instalar PSU atrás da bandeja da placa-mãe.
* **SEMPRE valide largura da câmara traseira.**
* **SEMPRE valide espaço para conectores modulares.**

# Fonte e Radiador

* Radiadores inferiores ou frontais podem interferir com:
  * PSU.
  * Cabos.
  * Cage de HDD.
* **SEMPRE considere espessura do radiador + fans.**

# Compatibilidade por Formato

| Fonte | Gabinete ATX | Gabinete mATX | Gabinete Mini-ITX/SFF |
|---|---:|---:|---:|
| **ATX** | **GERALMENTE COMPATÍVEL** | **DEPENDE** | **NORMALMENTE INCOMPATÍVEL** |
| **SFX** | **COMPATÍVEL COM BRACKET quando suportado** | **GERALMENTE COMPATÍVEL** | **COMPATÍVEL** |
| **SFX-L** | **COMPATÍVEL COM BRACKET quando suportado** | **DEPENDE DO COMPRIMENTO** | **VALIDAR COMPRIMENTO** |

* **SEMPRE consulte o manual do gabinete.**

# Fonte ATX de Alta Potência

* Modelos de 1000 W ou mais podem ser mais longos.
* **SEMPRE verificar profundidade antes de recomendar.**
* **NUNCA assumir que Full-Tower elimina todas as restrições.**

# Conectores e Cabos

* Validar:
  * ATX 24 pinos.
  * EPS CPU.
  * PCIe 6+2.
  * 12VHPWR.
  * 12V-2x6.
  * SATA.
* **NUNCA dobrar cabos de alta potência agressivamente para fazê-los caber.**

# Estados de Validação

## COMPATÍVEL

* Formato suportado.
* Comprimento dentro do limite.
* Espaço para cabos suficiente.
* Ventilação adequada.

## COMPATÍVEL COM RESTRIÇÕES

* Fonte cabe, mas:
  * Cage precisa ser reposicionado.
  * Bracket é necessário.
  * Espaço de cabos é limitado.

## VALIDAÇÃO NECESSÁRIA

* Modelo da PSU ou gabinete não identificado.
* Comprimento máximo desconhecido.

## NÃO RECOMENDADO

* Fonte cabe sem margem para cabos.
* Ventilação fica severamente obstruída.

## INCOMPATÍVEL

* Formato não suportado.
* Comprimento excede limite.
* Estrutura impede instalação.

# Regra de Decisão para IA

* **1. Identifique modelo exato da fonte.**
* **2. Identifique formato ATX/SFX/SFX-L.**
* **3. Registre dimensões físicas.**
* **4. Identifique gabinete exato.**
* **5. Consulte formatos suportados.**
* **6. Verifique comprimento máximo.**
* **7. Verifique cage de HDD.**
* **8. Verifique radiadores.**
* **9. Verifique espaço para cabos.**
* **10. Verifique ventilação.**
* **11. Classifique.**

# Formato Obrigatório

**Fonte/gabinete: COMPATÍVEL — formato, comprimento, cabos e ventilação validados.**

ou

**Fonte/gabinete: VALIDAÇÃO NECESSÁRIA — formato aparentemente suportado, porém comprimento real e espaço para cabos ainda precisam ser confirmados.**

# Regra Final

* **NUNCA aprove PSU apenas por wattagem.**
* **SEMPRE valide formato e comprimento.**
* **SEMPRE considere espaço para cabos.**
* **NUNCA bloqueie ventilação da fonte.**
