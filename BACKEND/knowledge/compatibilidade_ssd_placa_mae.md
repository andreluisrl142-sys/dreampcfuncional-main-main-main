# Compatibilidade de SSD com Placas-Mãe

## Tabela principal de compatibilidade

| Tipo de SSD | Interface física | Protocolo | Conector necessário na placa-mãe | Compatibilidade |
|---|---|---|---|---|
| **SSD SATA 2,5"** | SATA | AHCI/SATA | Porta SATA + alimentação SATA da fonte | **Compatível com placas que possuam porta SATA disponível** |
| **M.2 SATA** | M.2 | SATA/AHCI | Slot M.2 com suporte explícito a SATA | **Compatível somente se o slot M.2 aceitar SATA** |
| **M.2 NVMe PCIe 3.0** | M.2 | NVMe/PCIe | Slot M.2 PCIe/NVMe | **Compatível com slots PCIe 3.0, 4.0 ou 5.0 que suportem NVMe** |
| **M.2 NVMe PCIe 4.0** | M.2 | NVMe/PCIe | Slot M.2 PCIe/NVMe | **Compatível com slots PCIe 3.0, 4.0 ou 5.0 que suportem NVMe** |
| **M.2 NVMe PCIe 5.0** | M.2 | NVMe/PCIe | Slot M.2 PCIe/NVMe | **Compatível com slots PCIe 3.0, 4.0 ou 5.0 que suportem NVMe** |
| **SSD NVMe em adaptador PCIe** | PCIe | NVMe/PCIe | Slot PCIe compatível + suporte de BIOS quando necessário | **Compatibilidade depende da placa, adaptador e suporte de boot** |

## Matriz estrita de compatibilidade

| SSD | Slot SATA | M.2 SATA | M.2 NVMe PCIe 3.0 | M.2 NVMe PCIe 4.0 | M.2 NVMe PCIe 5.0 |
|---|---:|---:|---:|---:|---:|
| **SATA 2,5"** | **COMPATÍVEL** | **INCOMPATÍVEL** | **INCOMPATÍVEL** | **INCOMPATÍVEL** | **INCOMPATÍVEL** |
| **M.2 SATA** | **INCOMPATÍVEL DIRETAMENTE** | **COMPATÍVEL** | **INCOMPATÍVEL**, salvo slot híbrido com suporte SATA | **INCOMPATÍVEL**, salvo slot híbrido com suporte SATA | **INCOMPATÍVEL**, salvo slot híbrido com suporte SATA |
| **NVMe PCIe 3.0** | **INCOMPATÍVEL** | **INCOMPATÍVEL** | **COMPATÍVEL** | **COMPATÍVEL** | **COMPATÍVEL** |
| **NVMe PCIe 4.0** | **INCOMPATÍVEL** | **INCOMPATÍVEL** | **COMPATÍVEL COM VELOCIDADE LIMITADA AO PCIe 3.0** | **COMPATÍVEL** | **COMPATÍVEL** |
| **NVMe PCIe 5.0** | **INCOMPATÍVEL** | **INCOMPATÍVEL** | **COMPATÍVEL COM VELOCIDADE LIMITADA AO PCIe 3.0** | **COMPATÍVEL COM VELOCIDADE LIMITADA AO PCIe 4.0** | **COMPATÍVEL** |

## Regras obrigatórias

* **SEMPRE identifique se o SSD utiliza SATA ou NVMe antes de recomendar a instalação.**
* **NUNCA trate M.2 como protocolo. M.2 é formato físico; o SSD pode utilizar SATA ou PCIe/NVMe.**
* **SEMPRE confirme no manual da placa-mãe quais protocolos cada slot M.2 aceita.**
* **NUNCA recomende SSD M.2 SATA para slot que aceite exclusivamente PCIe/NVMe.**
* **NUNCA recomende SSD NVMe para slot M.2 que aceite exclusivamente SATA.**
* **SEMPRE confirme o comprimento físico aceito pelo slot M.2.**
* **SEMPRE confirme se o uso do slot M.2 desativa portas SATA ou divide pistas PCIe com outros dispositivos.**
* **NUNCA classifique PCIe 4.0 em slot PCIe 3.0 como incompatível.**
* **NUNCA classifique PCIe 5.0 em slot PCIe 4.0 como incompatível quando o slot suporta NVMe.**
* **SEMPRE informe que a velocidade será limitada pela geração PCIe mais lenta entre SSD e placa-mãe.**
* **SEMPRE valide suporte de boot NVMe em placas-mãe antigas.**

## Formatos físicos M.2

| Formato | Comprimento | Uso comum | Regra |
|---|---:|---|---|
| **2230** | 30 mm | Dispositivos compactos | Compatível somente se a placa possuir ponto de fixação para 2230 |
| **2242** | 42 mm | SSDs compactos | Compatível somente se a placa possuir ponto de fixação para 2242 |
| **2260** | 60 mm | SSDs menos comuns | Compatível somente se a placa possuir ponto de fixação para 2260 |
| **2280** | 80 mm | Padrão mais comum em desktops | **Formato preferencial em placas-mãe domésticas modernas** |
| **22110** | 110 mm | SSDs específicos ou profissionais | Compatível somente se a placa aceitar fisicamente 22110 |

## Chaves M.2

| Chave | Uso típico | Regra |
|---|---|---|
| **B-Key** | SATA ou PCIe limitado, conforme dispositivo | Verificar suporte específico do slot |
| **M-Key** | NVMe PCIe, normalmente x4 | **Padrão mais comum para SSD NVMe desktop** |
| **B+M-Key** | Frequentemente M.2 SATA ou PCIe limitado | **NUNCA presumir NVMe x4 apenas pelo formato físico** |

## Compatibilidade entre gerações PCIe

| SSD | Slot PCIe 3.0 | Slot PCIe 4.0 | Slot PCIe 5.0 |
|---|---:|---:|---:|
| **NVMe Gen3** | **COMPATÍVEL — Gen3** | **COMPATÍVEL — limitado ao SSD Gen3** | **COMPATÍVEL — limitado ao SSD Gen3** |
| **NVMe Gen4** | **COMPATÍVEL — limitado ao slot Gen3** | **COMPATÍVEL — Gen4** | **COMPATÍVEL — limitado ao SSD Gen4** |
| **NVMe Gen5** | **COMPATÍVEL — limitado ao slot Gen3** | **COMPATÍVEL — limitado ao slot Gen4** | **COMPATÍVEL — Gen5** |

## Largura de pistas PCIe

| Configuração | Resultado |
|---|---|
| SSD NVMe x4 em slot PCIe x4 | **COMPATÍVEL — desempenho integral da geração disponível** |
| SSD NVMe x4 em conexão limitada a x2 | **COMPATÍVEL — largura de banda reduzida** |
| SSD NVMe x2 em slot PCIe x4 | **COMPATÍVEL — limitado às pistas do SSD** |
| Slot M.2 sem suporte PCIe | **INCOMPATÍVEL com NVMe** |

## SSD SATA 2,5"

* **SEMPRE confirme a existência de uma porta SATA de dados livre.**
* **SEMPRE confirme a existência de um conector SATA de alimentação disponível na fonte.**
* **SSD SATA 2,5" NÃO utiliza slot M.2.**
* **NUNCA conecte o cabo SATA de dados sem alimentação SATA.**
* **NUNCA confunda SATA 2,5" com M.2 SATA.**
* SATA III opera com limite teórico de aproximadamente **6 Gb/s** no barramento.
* Um SSD SATA III funciona em controladores SATA compatíveis mais antigos, porém com velocidade limitada pelo controlador.

## M.2 SATA

* **SEMPRE verifique se o slot M.2 declara suporte a SATA.**
* A presença física de um slot M.2 **NÃO garante suporte a SSD M.2 SATA**.
* Algumas placas modernas possuem slots M.2 exclusivos para PCIe/NVMe.
* **NUNCA recomende M.2 SATA apenas porque o SSD encaixa fisicamente no slot.**
* Alguns slots M.2 SATA compartilham recursos com portas SATA tradicionais.
* **SEMPRE consulte o manual para identificar quais portas SATA são desativadas quando o M.2 SATA é instalado.**

## M.2 NVMe

* **SEMPRE confirme suporte a PCIe/NVMe no slot M.2.**
* Um SSD NVMe PCIe 4.0 pode funcionar em slot PCIe 3.0, porém operará no limite do PCIe 3.0.
* Um SSD NVMe PCIe 5.0 pode funcionar em slot PCIe 4.0 ou 3.0 quando houver retrocompatibilidade normal do slot, porém operará na geração inferior.
* **NUNCA prometa velocidade nominal máxima do SSD sem validar a geração e a largura de pistas do slot.**
* **SEMPRE verifique se o slot opera em x4 ou possui limitação a x2.**

## Compartilhamento de pistas e portas

* **SEMPRE consulte o diagrama de armazenamento da placa-mãe.**
* Em algumas placas, utilizar determinado slot M.2 pode desativar uma ou mais portas SATA.
* Em algumas placas, determinados slots M.2 dividem pistas com slots PCIe.
* Em algumas plataformas, utilizar um segundo ou terceiro M.2 pode alterar a largura de banda de outros dispositivos.
* **NUNCA considere todos os slots M.2 independentes sem consultar o manual.**
* **NUNCA recomende múltiplos SSDs sem verificar compartilhamento de pistas e portas.**

## Dissipação térmica

* SSDs NVMe de alto desempenho podem atingir temperaturas elevadas sob carga.
* **SEMPRE priorize dissipador para SSDs PCIe 4.0 e principalmente PCIe 5.0 de alto desempenho quando recomendado pelo fabricante.**
* **NUNCA instale dois dissipadores simultâneos sobre o mesmo SSD.**
* **SEMPRE remova a película protetora do thermal pad do dissipador antes da montagem.**
* **NUNCA obstrua componentes do SSD com pressão excessiva do dissipador.**

## Compatibilidade de boot

* **SEMPRE confirme suporte de BIOS/UEFI a boot NVMe em placas-mãe antigas.**
* Um SSD NVMe pode ser detectado pelo sistema operacional e ainda assim não ser utilizável como unidade de boot em determinadas plataformas antigas.
* **NUNCA prometa instalação do sistema operacional em NVMe sem validar suporte de boot quando a placa for de geração antiga.**
* Em sistemas modernos com UEFI, NVMe normalmente é suportado quando previsto pelo fabricante.

## Regras de decisão para IA

* **1. Identifique o modelo exato do SSD.**
* **2. Determine se ele é SATA 2,5", M.2 SATA ou M.2 NVMe.**
* **3. Identifique o formato físico M.2, quando aplicável.**
* **4. Identifique a geração PCIe do SSD, quando aplicável.**
* **5. Identifique o modelo exato da placa-mãe.**
* **6. Consulte as especificações de cada slot M.2.**
* **7. Confirme protocolo aceito: SATA, PCIe/NVMe ou ambos.**
* **8. Confirme o comprimento físico aceito pelo slot.**
* **9. Confirme geração PCIe e quantidade de pistas disponíveis.**
* **10. Verifique compartilhamento com portas SATA e slots PCIe.**
* **11. Verifique suporte de boot quando necessário.**
* **12. Classifique a combinação como compatível, compatível com limitações ou incompatível.**

## Regras rápidas

| Situação | Resultado |
|---|---|
| SSD SATA 2,5" + porta SATA disponível | **COMPATÍVEL** |
| M.2 SATA + slot M.2 com suporte SATA | **COMPATÍVEL** |
| M.2 SATA + slot exclusivo NVMe | **INCOMPATÍVEL** |
| NVMe Gen3 + M.2 PCIe Gen3 x4 | **COMPATÍVEL** |
| NVMe Gen3 + M.2 PCIe Gen4 x4 | **COMPATÍVEL — limitado ao SSD Gen3** |
| NVMe Gen4 + M.2 PCIe Gen3 x4 | **COMPATÍVEL — limitado ao slot Gen3** |
| NVMe Gen4 + M.2 PCIe Gen4 x4 | **COMPATÍVEL** |
| NVMe Gen4 + M.2 PCIe Gen5 x4 | **COMPATÍVEL — limitado ao SSD Gen4** |
| NVMe Gen5 + M.2 PCIe Gen4 x4 | **COMPATÍVEL — limitado ao slot Gen4** |
| NVMe Gen5 + M.2 PCIe Gen5 x4 | **COMPATÍVEL** |
| SSD M.2 2280 + slot que aceita apenas 2230 | **INCOMPATÍVEL FISICAMENTE** |
| SSD NVMe + slot M.2 exclusivo SATA | **INCOMPATÍVEL** |
| SSD M.2 SATA + slot M.2 exclusivo NVMe | **INCOMPATÍVEL** |
| SSD suportado fisicamente + protocolo não suportado | **INCOMPATÍVEL** |
| SSD suportado + compartilhamento de pistas | **COMPATÍVEL COM POSSÍVEIS LIMITAÇÕES** |
