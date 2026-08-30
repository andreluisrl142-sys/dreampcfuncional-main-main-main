# Chipsets de Placa-Mãe: Recursos, Limitações e Regras de Seleção

## Regra Fundamental

* **CHIPSET NÃO DEFINE SOZINHO A QUALIDADE DA PLACA-MÃE.**
* **NUNCA escolha placa-mãe apenas pelo nome do chipset.**
* **SEMPRE valide modelo exato, VRM, BIOS, memória, armazenamento, slots e conectividade.**
* **SEMPRE diferencie compatibilidade de plataforma de disponibilidade de recursos.**

# O que o Chipset Controla

* Pode participar da disponibilização de:
  * PCIe adicional.
  * USB.
  * SATA.
  * Rede.
  * Áudio.
  * Slots M.2.
  * Recursos de overclock conforme plataforma.
* **NUNCA assuma que todos os recursos teóricos do chipset aparecem em todas as placas.**
* Fabricantes podem implementar menos portas e lanes que o máximo permitido.

# Relação CPU × Chipset

* Parte das lanes PCIe modernas vem diretamente da CPU.
* Outras lanes e controladores podem vir do chipset.
* **SEMPRE identifique a origem das lanes quando desempenho ou compartilhamento for relevante.**
* **NUNCA trate todas as portas M.2 como equivalentes.**

# AMD AM4

## A520

* Segmento de entrada.
* Foco em:
  * Builds básicas.
  * CPUs de baixo e médio consumo.
* **NUNCA assumir VRM forte.**
* **NUNCA recomendar automaticamente para Ryzen 9 de alto consumo.**
* **SEMPRE validar BIOS e VRM.**

## B450

* Segmento intermediário de geração anterior.
* Amplo ecossistema AM4.
* Pode exigir BIOS para Ryzen posteriores.
* **SEMPRE validar versão de BIOS.**
* Recursos PCIe são mais limitados que plataformas posteriores.
* **NUNCA assumir PCIe 4.0 pleno.**

## X470

* Segmento superior da geração correspondente.
* Pode oferecer mais expansão que B450.
* **SEMPRE validar BIOS para CPUs posteriores.**
* **NUNCA usar "X" como sinônimo automático de VRM excelente.**

## B550

* Segmento intermediário AM4 mais recente.
* Adequado para muitos Ryzen 3000/5000.
* Pode oferecer PCIe 4.0 nas lanes principais associadas à CPU em configurações suportadas.
* **SEMPRE validar slot e lane específicos.**
* **NUNCA presumir que todos os M.2 operam em Gen4.**

## X570

* Segmento entusiasta AM4.
* Maior oferta potencial de PCIe e conectividade.
* **NUNCA assumir ausência de compartilhamento de lanes.**
* **SEMPRE validar topologia real da placa.**

# AMD AM5

## A620

* Segmento de entrada.
* Adequado para builds de custo reduzido.
* **SEMPRE validar VRM antes de CPUs de alto consumo.**
* **NUNCA recomendar automaticamente Ryzen 9 apenas pelo suporte de socket.**

## B650

* Segmento intermediário.
* Bom equilíbrio para Ryzen AM5.
* Recursos variam muito por modelo.
* **SEMPRE validar VRM, M.2 e USB.**

## B650E

* Variante com requisitos de conectividade PCIe superiores ao B650 convencional em pontos definidos pela plataforma.
* **NUNCA assumir que B650E e B650 possuem exatamente o mesmo layout de cada placa.**

## X670

* Segmento de alto desempenho.
* Maior expansão potencial.
* **SEMPRE validar implementação real.**

## X670E

* Segmento entusiasta.
* Maior foco em PCIe de geração elevada.
* **NUNCA comprar apenas pelo sufixo E se os recursos extras não forem necessários.**

## B850

* Segmento intermediário de geração posterior AM5.
* **SEMPRE validar BIOS, CPU Support List e recursos do modelo específico.**

## X870

* Segmento de alto desempenho.
* Pode incluir requisitos de conectividade modernos.
* **SEMPRE comparar recursos reais da placa.**

## X870E

* Segmento entusiasta.
* Maior potencial de expansão.
* **NUNCA considerar automaticamente melhor custo-benefício.**

# Intel LGA1700

## H610

* Entrada.
* Menor expansão.
* Menor número potencial de interfaces.
* **EVITE CPUs de alto consumo em modelos de VRM básico.**
* **NUNCA usar H610 como sinônimo de incompatibilidade; avaliar modelo.**

## B660

* Intermediário série 600.
* Suporte a CPUs posteriores pode exigir BIOS.
* **SEMPRE verificar BIOS para 13ª/14ª geração.**

## H670

* Segmento intermediário/superior da série 600.
* Pode oferecer mais I/O que B660.
* **NUNCA confundir maior I/O com VRM superior.**

## Z690

* Entusiasta série 600.
* Permite recursos avançados conforme CPU/plataforma.
* CPUs posteriores podem exigir BIOS.
* **SEMPRE validar BIOS.**

## B760

* Intermediário série 700.
* Adequado a grande variedade de CPUs.
* **SEMPRE validar VRM para i7/i9 de alto consumo.**

## H770

* Mais recursos de I/O que segmentos inferiores em configurações típicas.
* **NUNCA concluir qualidade elétrica pelo chipset.**

## Z790

* Alto desempenho/entusiasta.
* Pode ser usado com CPUs K e de alto consumo.
* **SEMPRE validar VRM e limites de potência.**
* **NUNCA assumir que toda Z790 é high-end.**

# Intel LGA1200

## H410

* Entrada.
* Principalmente 10ª geração.
* **NUNCA recomendar 11ª geração quando a plataforma/chipset não oferecer suporte.**

## B460

* Intermediário série 400.
* Foco em 10ª geração.
* **NUNCA assumir suporte a 11ª geração.**

## H470

* Pode suportar determinadas CPUs posteriores conforme fabricante/BIOS.
* **SEMPRE validar lista oficial.**

## Z490

* Segmento entusiasta série 400.
* Suporte a 11ª geração depende de placa e BIOS.
* **SEMPRE validar.**

## H510 / B560 / H570 / Z590

* Série 500.
* Suporte a 10ª/11ª geração conforme modelo.
* **SEMPRE validar CPU Support List.**

# Overclock de CPU

* O suporte depende de:
  * CPU.
  * Chipset.
  * BIOS.
  * VRM.
* **NUNCA assumir que CPU desbloqueada pode ser overclockada em qualquer placa.**
* **NUNCA assumir que chipset de overclock garante VRM adequado.**

# Overclock de Memória

* Pode ser oferecido mesmo em chipsets que não permitem overclock de CPU.
* **SEMPRE validar suporte da placa e IMC.**
* **NUNCA garantir XMP/EXPO.**

# PCIe

## Geração

* Pode variar por:
  * CPU.
  * Chipset.
  * Slot.
* **SEMPRE identificar qual dispositivo fornece as lanes.**
* **NUNCA dizer "placa é PCIe 4.0" como se todos os slots fossem Gen4.**

## Largura

* Slots físicos x16 podem operar em:
  * x16.
  * x8.
  * x4.
  * x1.
* **SEMPRE diferenciar tamanho físico de largura elétrica.**

# M.2

* Slots podem utilizar:
  * CPU lanes.
  * Chipset lanes.
* Podem compartilhar recursos com:
  * SATA.
  * PCIe.
  * Outros M.2.
* **SEMPRE consultar o manual.**
* **NUNCA considerar todos os M.2 independentes.**

# SATA

* Quantidade máxima teórica do chipset não garante mesma quantidade na placa.
* Uso de determinados M.2 pode desativar SATA.
* **SEMPRE validar mapa de compartilhamento.**

# USB

* Placas podem oferecer:
  * USB 2.0.
  * USB 3.x Type-A.
  * USB Type-C.
* **NUNCA inferir quantidade de portas pelo chipset.**
* **SEMPRE verificar painel traseiro e headers internos.**

# Rede

* Ethernet e Wi-Fi dependem de controladores implementados na placa.
* **NUNCA assumir Wi-Fi apenas pelo chipset.**
* **SEMPRE verificar variante exata do modelo.**

# Áudio

* Codec de áudio não é definido somente pelo chipset.
* **SEMPRE verificar codec e implementação da placa.**

# VRM

* **CHIPSET NÃO DETERMINA VRM.**
* Duas placas B550 podem ter capacidade elétrica muito diferente.
* Duas Z790 podem ter VRMs muito diferentes.
* **SEMPRE usar arquivo específico de VRM para decisão final.**

# Formato da Placa

* Mesmo chipset pode existir em:
  * Mini-ITX.
  * Micro-ATX.
  * ATX.
  * E-ATX.
* **NUNCA inferir recursos físicos apenas pelo chipset.**

# BIOS

* Chipset compatível ainda pode exigir BIOS.
* **SEMPRE validar CPU Support List e versão mínima.**

# Regra de Seleção por Perfil

## Build de Entrada

* Priorizar:
  * Compatibilidade.
  * VRM suficiente.
  * M.2 necessário.
  * USB necessário.
* **NUNCA pagar por chipset premium sem necessidade.**

## Gaming Intermediário

* Priorizar:
  * GPU.
  * VRM suficiente.
  * RAM adequada.
  * Pelo menos armazenamento compatível.
* **NUNCA reduzir GPU significativamente apenas para comprar chipset superior sem benefício real.**

## Gaming High-End

* Priorizar:
  * VRM forte.
  * Expansão.
  * Lanes adequadas.
  * Múltiplos M.2.
  * Rede/USB conforme necessidade.

## Workstation

* Validar:
  * Número de slots.
  * Lanes.
  * Armazenamento.
  * Rede.
  * VRM.
* **SEMPRE mapear compartilhamento de recursos.**

# Estados

## COMPATÍVEL

* CPU suportada.
* BIOS adequada.
* Recursos necessários presentes.

## COMPATÍVEL COM RESTRIÇÕES

* CPU suportada, mas:
  * M.2 compartilha lanes.
  * Menor número de USB.
  * PCIe opera em geração/largura inferior.
  * Recursos opcionais ausentes.

## VALIDAÇÃO NECESSÁRIA

* Modelo exato não conhecido.
* BIOS não confirmada.
* Topologia PCIe/M.2 desconhecida.

## NÃO RECOMENDADO

* VRM insuficiente.
* Recursos críticos ausentes.
* Plataforma excessivamente limitada para o uso.

## INCOMPATÍVEL

* Soquete incompatível.
* CPU não suportada.
* Padrão de RAM incompatível.

# Matriz de Raciocínio

| Pergunta | Regra |
|---|---|
| Mesmo chipset = mesma qualidade? | **NÃO** |
| Chipset define VRM? | **NÃO** |
| Chipset define todos os M.2? | **NÃO** |
| Chipset define todas as portas USB? | **NÃO** |
| Chipset garante BIOS compatível? | **NÃO** |
| Chipset ajuda a definir recursos máximos da plataforma? | **SIM** |
| Modelo exato da placa ainda precisa ser validado? | **SEMPRE** |

# Regra de Decisão para IA

* **1. Identifique CPU e socket.**
* **2. Identifique chipset.**
* **3. Identifique modelo exato da placa.**
* **4. Confirme BIOS.**
* **5. Verifique VRM.**
* **6. Verifique RAM.**
* **7. Verifique PCIe.**
* **8. Verifique M.2/SATA.**
* **9. Verifique USB.**
* **10. Verifique rede e áudio se relevantes.**
* **11. Verifique formato físico.**
* **12. Classifique.**

# Regra Final

* **NUNCA compre ou recomende placa-mãe apenas pelo chipset.**
* **NUNCA trate chipset como sinônimo de qualidade.**
* **SEMPRE compare modelo exato e recursos necessários.**
