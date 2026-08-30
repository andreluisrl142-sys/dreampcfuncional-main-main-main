# Compatibilidade de Barramento PCIe: Gerações, Linhas (Lanes) e Retrocompatibilidade de SSDs NVMe

## Largura de Banda por Geração PCIe

## Regra Fundamental

* **SEMPRE diferencie taxa bruta de sinalização, largura de banda útil do enlace e velocidade real do SSD.**
* **NUNCA trate GT/s como GB/s.**
* **NUNCA multiplique diretamente GT/s por número de lanes sem considerar codificação e overhead de protocolo.**
* **SEMPRE considere a geração PCIe e a largura elétrica do enlace simultaneamente.**

## PCIe 3.0

* Taxa de sinalização: **8 GT/s por lane**.
* Codificação: **128b/130b**.
* Eficiência estrutural da codificação: aproximadamente **98,46%**.
* Largura de banda útil aproximada por lane, por direção: **0,985 GB/s**.
* Largura de banda útil aproximada em x4, por direção: **3,94 GB/s**.
* SSDs NVMe PCIe 3.0 x4 normalmente atingem até aproximadamente **3,0 a 3,5 GB/s** de leitura sequencial em produtos de alto desempenho.
* **NUNCA espere 3,94 GB/s reais de payload de aplicação.**

## PCIe 4.0

* Taxa de sinalização: **16 GT/s por lane**.
* Codificação: **128b/130b**.
* Eficiência estrutural da codificação: aproximadamente **98,46%**.
* Largura de banda útil aproximada por lane, por direção: **1,969 GB/s**.
* Largura de banda útil aproximada em x4, por direção: **7,88 GB/s**.
* SSDs NVMe PCIe 4.0 x4 de alto desempenho normalmente atingem aproximadamente **5,0 a 7,5 GB/s** de leitura sequencial.
* **SEMPRE considere controlador NAND, número de canais, firmware e temperatura antes de prever velocidade real.**

## PCIe 5.0

* Taxa de sinalização: **32 GT/s por lane**.
* Codificação: **128b/130b**.
* Eficiência estrutural da codificação: aproximadamente **98,46%**.
* Largura de banda útil aproximada por lane, por direção: **3,938 GB/s**.
* Largura de banda útil aproximada em x4, por direção: **15,75 GB/s**.
* SSDs NVMe PCIe 5.0 x4 de alto desempenho podem ultrapassar **10 GB/s** e atingir aproximadamente **12 a 14+ GB/s** em leitura sequencial, dependendo do controlador e NAND.
* **NUNCA assuma que todo SSD Gen5 alcança o limite teórico do enlace.**

## PCIe 6.0

* Taxa de sinalização: **64 GT/s por lane**.
* Modulação: **PAM4**.
* PCIe 6.0 utiliza **FLIT Mode**, **FEC** e **CRC** em vez da codificação 128b/130b usada nas gerações 3.0, 4.0 e 5.0.
* A taxa efetiva por lane é aproximadamente o dobro da geração PCIe 5.0.
* Largura de banda útil de enlace aproximada por lane, por direção: **até cerca de 7,5 a 7,9 GB/s**, dependendo do overhead considerado.
* Largura de banda útil aproximada em x4, por direção: **cerca de 30 a 31,5 GB/s**.
* **NUNCA aplique 128b/130b ao PCIe 6.0.**
* **SEMPRE considere overhead de FLIT, FEC, CRC e protocolo ao calcular payload real.**

## Tabela de Largura de Banda

| Geração | Taxa Bruta | Codificação / Modulação | Aproximado por Lane | Aproximado x4 | Faixa Prática de SSD x4 |
|---|---:|---|---:|---:|---:|
| **PCIe 3.0** | **8 GT/s** | **128b/130b** | **0,985 GB/s** | **3,94 GB/s** | **~3,0 a 3,5 GB/s** |
| **PCIe 4.0** | **16 GT/s** | **128b/130b** | **1,969 GB/s** | **7,88 GB/s** | **~5,0 a 7,5 GB/s** |
| **PCIe 5.0** | **32 GT/s** | **128b/130b** | **3,938 GB/s** | **15,75 GB/s** | **~10 a 14+ GB/s** |
| **PCIe 6.0** | **64 GT/s** | **PAM4 + FLIT + FEC + CRC** | **~7,5 a 7,9 GB/s** | **~30 a 31,5 GB/s** | **Depende da implementação** |

## Codificação 128b/130b

* PCIe 3.0, 4.0 e 5.0 utilizam **128b/130b**.
* A cada 128 bits úteis são transmitidos 130 bits físicos no esquema de codificação.
* Overhead estrutural aproximado: **1,54%**.
* **SEMPRE aplique o fator 128/130 ao calcular a taxa útil de sinalização das gerações 3.0 a 5.0.**
* **NUNCA use a eficiência 8b/10b de PCIe 1.0/2.0 em PCIe 3.0 ou superior.**

## PCIe 6.0: PAM4, FLIT e FEC

* PCIe 6.0 utiliza **PAM4**, transportando mais informação por símbolo que NRZ.
* O protocolo introduz **Forward Error Correction — FEC**.
* Utiliza **FLIT Mode** para transporte estruturado dos dados.
* **SEMPRE trate PCIe 6.0 como arquitetura de sinalização diferente de Gen3/4/5.**
* **NUNCA calcule PCIe 6.0 como 64 GT/s × 128/130.**

## Regras de Retrocompatibilidade e Gargalos

## Regra Imperativa do Elo Mais Fraco

* **A velocidade final é limitada pela menor geração PCIe e pela menor largura elétrica negociada entre host e SSD.**
* **SEMPRE aplique: velocidade final = menor capacidade entre SSD, slot, CPU, chipset e configuração de lanes.**
* **NUNCA espere desempenho Gen5 em slot Gen4.**
* **NUNCA espere desempenho x4 em slot conectado eletricamente como x2.**

## SSD PCIe 5.0 em Slot PCIe 5.0 x4

* Resultado: **PCIe 5.0 x4**.
* Limite do enlace: aproximadamente **15,75 GB/s por direção**.
* **COMPATÍVEL EM VELOCIDADE MÁXIMA DO ENLACE.**

## SSD PCIe 5.0 em Slot PCIe 4.0 x4

* Resultado negociado: **PCIe 4.0 x4**.
* Limite do enlace: aproximadamente **7,88 GB/s por direção**.
* O SSD permanece funcional.
* A velocidade máxima fica limitada ao PCIe 4.0.
* **COMPATÍVEL COM GARGALO DE GERAÇÃO.**

## SSD PCIe 5.0 em Slot PCIe 3.0 x4

* Resultado negociado: **PCIe 3.0 x4**.
* Limite do enlace: aproximadamente **3,94 GB/s por direção**.
* O SSD permanece funcional quando slot e firmware suportam NVMe.
* **COMPATÍVEL COM GARGALO SEVERO DE GERAÇÃO.**
* **NUNCA recomende SSD Gen5 caro para slot Gen3 quando não houver plano real de reutilização futura.**

## SSD PCIe 4.0 em Slot PCIe 5.0 x4

* Resultado negociado: **PCIe 4.0 x4**.
* O slot Gen5 reduz automaticamente para a geração suportada pelo SSD.
* **COMPATÍVEL.**
* **NUNCA espere velocidade Gen5 de um controlador Gen4.**

## SSD PCIe 3.0 em Slot PCIe 4.0 ou 5.0 x4

* Resultado negociado: **PCIe 3.0 x4**.
* **COMPATÍVEL.**
* O SSD é o elo limitante.
* **NUNCA considere slot mais moderno como multiplicador de velocidade de SSD antigo.**

## Matriz de Retrocompatibilidade

| SSD | Slot Gen3 x4 | Slot Gen4 x4 | Slot Gen5 x4 |
|---|---|---|---|
| **NVMe Gen3 x4** | **Gen3 x4** | **Gen3 x4** | **Gen3 x4** |
| **NVMe Gen4 x4** | **Gen3 x4** | **Gen4 x4** | **Gen4 x4** |
| **NVMe Gen5 x4** | **Gen3 x4** | **Gen4 x4** | **Gen5 x4** |

## Gargalo por Quantidade de Lanes

| SSD | Slot x1 | Slot x2 | Slot x4 |
|---|---|---|---|
| **SSD x4** | **Limitado a x1** | **Limitado a x2** | **x4 integral** |
| **SSD x2** | **Limitado a x1** | **x2 integral** | **Limitado pelo SSD a x2** |

* **SEMPRE confirme largura elétrica real do slot M.2.**
* **NUNCA assuma x4 apenas porque o slot é M.2 Key M.**

## Distribuição de Linhas e Conectores M.2

## M.2

* **M.2 define formato físico e pinagem; NÃO define sozinho o protocolo.**
* Um dispositivo M.2 pode utilizar:
  * PCIe/NVMe.
  * SATA.
  * USB em aplicações específicas.
* **NUNCA trate M.2 como sinônimo de NVMe.**

## Key M

* Key M é comum em SSDs NVMe de alto desempenho.
* Pode suportar até **PCIe x4** quando host e dispositivo forem projetados para isso.
* Módulos NVMe 2280 de desktop normalmente utilizam **Key M**.
* **SEMPRE prefira Key M para SSD NVMe PCIe x4.**
* **NUNCA assuma que todo slot Key M suporta todas as gerações PCIe.**

## Key B

* Key B pode transportar:
  * SATA.
  * PCIe em quantidade limitada conforme o projeto.
* PCIe em Key B normalmente é associado a até **x2**.
* **SEMPRE consulte o manual da placa.**

## Key B+M

* Um módulo B+M possui recortes compatíveis fisicamente com determinados sockets B e M.
* É comum em:
  * SSDs M.2 SATA.
  * Alguns dispositivos PCIe x2.
* **NUNCA assuma que B+M significa PCIe x4.**
* **NUNCA assuma que encaixe físico garante compatibilidade de protocolo.**

## Regra Física de Chaveamento

* **SEMPRE confirme keying do módulo e do socket.**
* **NUNCA force um módulo em socket com chave incompatível.**
* **SEMPRE confirme protocolo elétrico além do encaixe físico.**

## Formatos M.2

| Formato | Largura | Comprimento |
|---|---:|---:|
| **2230** | **22 mm** | **30 mm** |
| **2242** | **22 mm** | **42 mm** |
| **2260** | **22 mm** | **60 mm** |
| **2280** | **22 mm** | **80 mm** |
| **22110** | **22 mm** | **110 mm** |

* **SEMPRE confirme o comprimento suportado pelo ponto de fixação da placa-mãe.**
* **NUNCA instale módulo sem fixação mecânica correta.**

## PCIe x2 vs x4 em M.2

* M.2 NVMe x4 utiliza até quatro lanes PCIe.
* Um slot limitado eletricamente a x2 reduz pela metade a largura teórica disponível em relação a x4 da mesma geração.
* **SEMPRE leia a especificação elétrica do slot, não apenas seu formato físico.**

## Origem das Lanes

* Slots M.2 podem receber lanes diretamente:
  * Da CPU.
  * Do chipset.
* M.2 ligado à CPU normalmente possui:
  * Menor latência.
  * Caminho direto.
  * Menor disputa com dispositivos do chipset.
* M.2 ligado ao chipset compartilha a conexão chipset-CPU.
* **SEMPRE priorize o slot ligado à CPU para o SSD principal de maior desempenho.**
* **NUNCA trate todos os M.2 como equivalentes.**

## Compartilhamento de Barramento

* Um slot M.2 pode compartilhar recursos com:
  * Portas SATA.
  * Slots PCIe.
  * Outros M.2.
* Ao ocupar determinado M.2, a placa pode:
  * Desativar uma porta SATA.
  * Desativar um slot PCIe.
  * Reduzir lanes de outro slot.
  * Alterar x16 para x8.
* **SEMPRE consulte a tabela de compartilhamento do manual da placa-mãe.**
* **NUNCA recomende múltiplos SSDs sem validar os conflitos de lanes.**

## PCIe Bifurcation

* Bifurcation divide um conjunto de lanes.
* Exemplos:
  * **x16 → x8/x8**.
  * **x16 → x8/x4/x4**.
  * **x16 → x4/x4/x4/x4**.
* Pode ser necessária em adaptadores que suportam múltiplos SSDs NVMe.
* **SEMPRE confirme suporte de CPU, placa-mãe e BIOS ao modo desejado.**
* **NUNCA use adaptador passivo de quatro M.2 esperando quatro SSDs funcionais sem suporte x4/x4/x4/x4.**

## Compartilhamento com GPU

* Em algumas plataformas, utilizar M.2 ligado à CPU pode dividir lanes com o slot gráfico principal.
* Possíveis resultados:
  * GPU x16 → x8.
  * M.2 recebe x4 dedicado.
* **SEMPRE verifique a topologia da placa antes de ocupar slots Gen5 adicionais.**
* **NUNCA assuma que todos os M.2 Gen5 são gratuitos em termos de lanes.**

## Desligamento de Portas SATA

* Determinados slots M.2 compartilham controladores com SATA.
* Ao instalar um SSD:
  * Uma ou mais portas SATA podem ser desativadas.
* **SEMPRE identifique exatamente quais portas são desativadas.**
* **NUNCA conecte unidade crítica em porta SATA compartilhada sem validar o comportamento.**

## Alertas de Proteção Térmica e Modos de Energia

## Consumo Elétrico

* Controladores NVMe mais rápidos tendem a consumir mais energia.
* SSDs PCIe 4.0 high-end podem exigir dissipação ativa ou passiva eficiente.
* SSDs PCIe 5.0 high-end podem atingir níveis térmicos significativamente superiores.
* **SEMPRE trate Gen5 high-end como dispositivo térmico crítico.**
* **NUNCA instale SSD Gen5 de alto desempenho sem dissipador adequado.**

## Regra de Dissipação

* SSD PCIe 3.0:
  * Dissipador pode ser opcional em muitos modelos.
* SSD PCIe 4.0 de alto desempenho:
  * **SEMPRE utilize dissipador quando recomendado pelo fabricante.**
  * **PREFIRA dissipador de placa-mãe com thermal pad adequado.**
* SSD PCIe 5.0:
  * **SEMPRE utilize dissipador robusto.**
  * **SEMPRE siga a solução térmica recomendada pelo fabricante.**
  * Em modelos de consumo elevado, **PREFIRA dissipadores massivos ou soluções com ventilação quando especificado.**
* **NUNCA opere SSD Gen5 high-end continuamente sem solução térmica apropriada.**

## Thermal Throttling

* Thermal Throttling ocorre quando o controlador reduz frequência ou atividade para manter temperatura dentro do limite.
* Consequências:
  * Queda de leitura.
  * Queda de escrita.
  * Aumento de latência.
  * Oscilação de throughput.
* **SEMPRE trate queda abrupta de desempenho após alguns segundos de escrita como possível limitação térmica ou esgotamento de cache SLC.**
* **NUNCA atribua automaticamente toda queda de escrita ao thermal throttling.**
* **SEMPRE diferencie temperatura de esgotamento de cache pseudo-SLC.**

## Escrita Contínua

* SSDs podem utilizar cache SLC ou pseudo-SLC para acelerar gravações.
* Quando o cache é esgotado:
  * A velocidade pode cair significativamente.
* Se o controlador também atingir limite térmico:
  * A queda pode ser ainda maior.
* **SEMPRE teste escrita sustentada para avaliar comportamento real.**
* **NUNCA use apenas benchmark curto para classificar desempenho sustentado.**

## Thermal Pad

* **SEMPRE remova a película protetora antes da instalação.**
* **SEMPRE confirme contato uniforme entre dissipador e controlador/NAND quando o projeto exigir.**
* **NUNCA empilhe dois dissipadores sem necessidade.**
* **NUNCA aplique pressão mecânica excessiva sobre o PCB do SSD.**

## Fluxo de Ar

* **SEMPRE mantenha circulação de ar sobre a área M.2 em sistemas high-end.**
* SSDs localizados abaixo da GPU podem receber ar quente.
* **NUNCA assuma que o dissipador resolve totalmente um gabinete sem airflow.**

## Modos de Energia PCIe

* PCIe suporta estados de economia de energia.
* Mecanismos podem incluir:
  * ASPM.
  * Estados de baixa potência do link.
  * Estados de energia NVMe.
* Esses mecanismos reduzem consumo em idle.
* **SEMPRE mantenha políticas de energia compatíveis com estabilidade do sistema.**
* **NUNCA desabilite permanentemente economia de energia sem necessidade técnica.**

## ASPM

* **ASPM — Active State Power Management** reduz consumo do link PCIe quando o tráfego é baixo.
* Pode adicionar pequena latência na transição de estados.
* **SEMPRE preserve ASPM em notebooks e sistemas focados em eficiência, salvo problema confirmado de compatibilidade.**

## Estados de Energia NVMe

* Controladores NVMe podem alternar entre estados de potência.
* Estados de baixo consumo reduzem:
  * Temperatura em idle.
  * Consumo energético.
* **SEMPRE utilize firmware e drivers adequados para gerenciamento correto.**

## Alertas de Compatibilidade

| Situação | Resultado |
|---|---|
| **SSD Gen5 x4 em slot Gen5 x4** | **COMPATÍVEL — DESEMPENHO MÁXIMO DO ENLACE** |
| **SSD Gen5 x4 em slot Gen4 x4** | **COMPATÍVEL — LIMITADO A GEN4** |
| **SSD Gen5 x4 em slot Gen3 x4** | **COMPATÍVEL — LIMITADO A GEN3** |
| **SSD Gen4 x4 em slot Gen5 x4** | **COMPATÍVEL — LIMITADO AO SSD GEN4** |
| **SSD Gen3 x4 em slot Gen5 x4** | **COMPATÍVEL — LIMITADO AO SSD GEN3** |
| **SSD x4 em slot elétrico x2** | **COMPATÍVEL — LIMITADO A x2** |
| **M.2 SATA em slot exclusivo NVMe** | **INCOMPATÍVEL** |
| **NVMe em slot exclusivo SATA** | **INCOMPATÍVEL** |
| **Key incompatível fisicamente** | **INCOMPATÍVEL FISICAMENTE** |
| **M.2 ocupado e porta SATA compartilhada** | **PORTA SATA PODE SER DESATIVADA** |
| **Adaptador multi-NVMe sem bifurcação** | **FUNCIONALIDADE PARCIAL OU INCOMPATÍVEL** |
| **Gen5 high-end sem dissipador** | **NÃO RECOMENDAR** |
| **SSD em throttling térmico** | **DESEMPENHO REDUZIDO** |

## Regra de Seleção Automática por IA

* **1. Identifique o modelo exato do SSD.**
* **2. Identifique a geração PCIe do controlador.**
* **3. Identifique se o SSD opera em x2 ou x4.**
* **4. Identifique Key M, B ou B+M.**
* **5. Identifique comprimento físico 2230/2242/2260/2280/22110.**
* **6. Identifique o protocolo: NVMe/PCIe ou SATA.**
* **7. Identifique geração e largura elétrica do slot M.2.**
* **8. Identifique se as lanes vêm da CPU ou chipset.**
* **9. Identifique compartilhamento com SATA, PCIe e GPU.**
* **10. Confirme suporte a bifurcação quando houver adaptadores multi-NVMe.**
* **11. Aplique a regra do elo mais fraco para determinar velocidade máxima.**
* **12. Verifique necessidade de dissipador.**
* **13. Considere thermal throttling em Gen4/Gen5 de alto desempenho.**
* **14. NUNCA aprove compatibilidade apenas pelo encaixe físico M.2.**
* **15. NUNCA prometa velocidade nominal sem validar geração, lanes, temperatura e controlador.**

## Matriz de Validação Final

* **SEMPRE diferencie M.2 de NVMe.**
* **SEMPRE diferencie geração PCIe de quantidade de lanes.**
* **SEMPRE diferencie velocidade teórica de velocidade real.**
* **SEMPRE aplique retrocompatibilidade pela menor geração negociada.**
* **SEMPRE verifique compartilhamento de lanes.**
* **SEMPRE verifique dissipação térmica em SSDs de alto desempenho.**
* **NUNCA use 128b/130b para calcular PCIe 6.0.**
* **NUNCA trate Key B+M como garantia de NVMe x4.**
* **NUNCA ignore redução de velocidade causada por link x2.**
