# Dimensionamento, Eficiência e Certificações de Fontes de Alimentação (PSU) para Computadores

## Anatomia de uma Fonte e Barramentos Críticos

* **SEMPRE dimensione a PSU pela capacidade real de entrega, qualidade da plataforma, proteções e comportamento sob carga.**
* **NUNCA escolha uma fonte apenas pela potência escrita na etiqueta.**
* **NUNCA trate certificação de eficiência como prova isolada de qualidade elétrica.**
* **SEMPRE verifique a potência disponível no barramento de +12 V.**

## Barramento de +12 V

* O **+12 V é o principal barramento de potência em PCs modernos**.
* CPU, GPU, bombas, ventoinhas e conversores da placa-mãe dependem majoritariamente de +12 V.
* **SEMPRE verifique a corrente máxima disponível em +12 V.**
* Use a relação **Potência = Tensão × Corrente**.
* Exemplo: **12 V × 54 A = 648 W** disponíveis em +12 V.
* **NUNCA aprove uma PSU moderna de alta potência se a capacidade de +12 V for inadequada para CPU + GPU.**

## Single-Rail

* Single-rail utiliza um limite principal de corrente no +12 V ou uma configuração equivalente.
* **Single-rail NÃO significa automaticamente melhor qualidade.**
* **Single-rail NÃO significa ausência de OCP.**
* **SEMPRE confirme OCP, OPP e demais proteções.**

## Multi-Rail

* Multi-rail divide o +12 V em múltiplas zonas de proteção contra sobrecorrente.
* **Multi-rail NÃO significa múltiplos transformadores independentes.**
* **SEMPRE distribua cargas elevadas conforme o manual da PSU.**
* **NUNCA concentre uma GPU de alto consumo em um rail com limite insuficiente.**

## Barramentos +5 V, +3,3 V e +5VSB

* +5 V e +3,3 V alimentam circuitos auxiliares, armazenamento, USB e lógica da plataforma.
* +5VSB fornece energia em standby.
* **SEMPRE respeite o limite combinado de +3,3 V e +5 V.**
* **NUNCA some os limites individuais ignorando o limite combinado declarado pelo fabricante.**

## Capacitores

* **SEMPRE prefira capacitores eletrolíticos de 105 °C nas posições críticas.**
* Capacitores japoneses de fabricantes reconhecidos são comuns em plataformas de alta qualidade.
* **NUNCA trate a expressão "capacitores japoneses" como garantia absoluta da PSU inteira.**
* **SEMPRE avalie também projeto, MOSFETs, controladores, transformador, soldagem, ventilação e proteções.**

## Topologia e PFC

* **SEMPRE prefira plataformas modernas com LLC ressonante e conversão DC-DC em sistemas de médio e alto consumo.**
* **EVITE projetos antigos de regulação em grupo em PCs modernos de alto desempenho.**
* **SEMPRE prefira PFC ativo.**
* **PFC NÃO substitui DPS, filtro de linha ou instalação elétrica adequada.**

## Conectores Críticos

* **ATX 24 pinos:** alimentação principal da placa-mãe.
* **EPS 4+4/8 pinos:** alimentação da CPU.
* **PCIe 6+2 pinos:** alimentação tradicional de GPU.
* **12VHPWR / 12V-2x6:** alimentação de GPUs de alta potência.
* **NUNCA confunda EPS de CPU com PCIe de GPU.**
* **NUNCA use cabos modulares de outra PSU sem compatibilidade oficial.**
* **NUNCA utilize adaptadores SATA para PCIe em GPUs de alto consumo.**
* **SEMPRE prefira cabos PCIe independentes para GPUs com múltiplos conectores de alto consumo.**

## ATX 3.0, ATX 3.1, 12VHPWR e 12V-2x6

* **SEMPRE priorize ATX 3.x para GPUs modernas com grandes transientes de potência.**
* ATX 3.0 introduziu requisitos mais rigorosos para excursões temporárias de potência.
* ATX 3.1 utiliza o **12V-2x6** nas plataformas correspondentes.
* **SEMPRE prefira ATX 3.1 quando preço e qualidade forem equivalentes.**
* **SEMPRE prefira cabo 12V-2x6 nativo da PSU quando a GPU utilizar esse padrão.**
* **NUNCA deixe 12VHPWR ou 12V-2x6 parcialmente conectado.**
* **NUNCA faça dobra agressiva imediatamente na saída do conector.**
* **NUNCA aplique tensão lateral excessiva no cabo.**

## Certificações de Eficiência e Testes Regulares

## Eficiência

* Eficiência indica quanto da energia retirada da tomada é convertida em energia útil para o PC.
* A energia restante é dissipada principalmente como calor.
* Exemplo: para fornecer **450 W DC a 90% de eficiência**, a PSU retira aproximadamente **500 W AC**, com cerca de **50 W de perdas**.
* **NUNCA subtraia a perda de eficiência da potência nominal DC da PSU.**

## 80 PLUS — 115 V Interno Não Redundante

| Certificação | 10% | 20% | 50% | 100% |
|---|---:|---:|---:|---:|
| **Standard / White** | — | **80%** | **80%** | **80%** |
| **Bronze** | — | **82%** | **85%** | **82%** |
| **Silver** | — | **85%** | **88%** | **85%** |
| **Gold** | — | **87%** | **90%** | **87%** |
| **Platinum** | — | **90%** | **92%** | **89%** |
| **Titanium** | **90%** | **92%** | **94%** | **90%** |

## 80 PLUS — 230 V EU Interno Não Redundante

| Certificação | 10% | 20% | 50% | 100% |
|---|---:|---:|---:|---:|
| **Standard / White** | — | **82%** | **85%** | **82%** |
| **Bronze** | — | **85%** | **88%** | **85%** |
| **Silver** | — | **87%** | **90%** | **87%** |
| **Gold** | — | **90%** | **92%** | **89%** |
| **Platinum** | — | **92%** | **94%** | **90%** |
| **Titanium** | **90%** | **94%** | **96%** | **91%** |

## Regras para 80 PLUS

* **80 PLUS mede eficiência; NÃO mede sozinho qualidade elétrica, segurança, ripple ou ruído acústico.**
* **NUNCA aprove uma PSU somente porque possui selo 80 PLUS.**
* **SEMPRE diferencie testes em 115 V e 230 V.**
* **SEMPRE valide o modelo exato no banco oficial quando possível.**

## Cybenetics

* **ETA:** certificação de eficiência.
* **LAMBDA:** certificação de ruído acústico.
* **SAFE:** certificação específica de segurança e operação correta.
* **SEMPRE diferencie eficiência, ruído e segurança.**
* **NUNCA trate ETA ou LAMBDA como substitutos de testes de proteção elétrica.**

## Regras de Dimensionamento por Consumo de CPU + GPU

## Regra Imperativa de Margem

* **SEMPRE aplique margem de segurança de 20% a 30% sobre o consumo máximo estimado do sistema.**
* **NUNCA dimensione a PSU para operar continuamente exatamente no limite nominal.**
* **SEMPRE considere picos transitórios da GPU.**
* **SEMPRE considere consumo da CPU em boost, não apenas TDP nominal.**
* **SEMPRE inclua placa-mãe, RAM, SSD, ventoinhas, bombas e controladoras no cálculo.**

## Fórmula Base

**Potência recomendada = (GPU máxima + CPU máxima + restante da plataforma) × 1,20 a 1,30**

## Reserva para o Restante da Plataforma

| Sistema | Reserva |
|---|---:|
| **PC simples** | **50 W a 75 W** |
| **PC gamer comum** | **75 W a 100 W** |
| **PC de alto desempenho** | **100 W a 150 W** |
| **Workstation** | **150 W ou mais conforme os componentes** |

## Tabela Estrita de Dimensionamento

| GPU | CPU | Restante | PSU mínima | PSU preferencial |
|---:|---:|---:|---:|---:|
| **75 W** | **65 W** | 60 W | **350 W** | **450 W** |
| **150 W** | **65 W** | 75 W | **450 W** | **550 W** |
| **180 W** | **105 W** | 75 W | **550 W** | **650 W** |
| **220 W** | **105 W** | 80 W | **550 W** | **650 W** |
| **250 W** | **125 W** | 90 W | **650 W** | **750 W** |
| **300 W** | **125 W** | 100 W | **750 W** | **850 W** |
| **300 W** | **170 W** | 100 W | **750 W** | **850 W** |
| **350 W** | **170 W** | 110 W | **850 W** | **1000 W** |
| **350 W** | **200 W** | 110 W | **850 W** | **1000 W** |
| **400 W** | **200 W** | 120 W | **1000 W** | **1000 W a 1200 W** |
| **450 W** | **250 W** | 120 W | **1000 W ATX 3.x de alta qualidade** | **1200 W** |

## Regras por Classe de Consumo

* GPU até **150 W** + CPU até **65 W**: **450 W a 550 W**.
* GPU entre **150 W e 250 W** + CPU entre **65 W e 125 W**: **550 W a 750 W**.
* GPU entre **250 W e 350 W** + CPU entre **105 W e 200 W**: **750 W a 1000 W**.
* GPU entre **350 W e 450 W** + CPU entre **125 W e 250 W**: **850 W a 1200 W**.
* **SEMPRE use o cálculo completo quando CPU ou GPU ultrapassar essas faixas.**
* **NUNCA use somente a recomendação de wattagem impressa na caixa da GPU sem considerar o restante do sistema.**

## Picos Transitórios

* GPUs modernas podem exceder o consumo médio por períodos muito curtos.
* **SEMPRE considere resposta a transientes.**
* **NUNCA dimensione usando apenas consumo médio em jogos.**
* Em plataformas ATX 3.x, a PSU deve suportar excursões temporárias acima da potência nominal conforme os requisitos da especificação.
* **SEMPRE priorize PSU ATX 3.x de qualidade em GPUs high-end modernas.**

## Proteções Elétricas Obrigatórias

## OCP — Over Current Protection

* Protege contra corrente excessiva.
* **SEMPRE exija OCP funcional.**

## OVP — Over Voltage Protection

* Protege contra tensão excessiva.
* **SEMPRE exija OVP funcional.**

## UVP — Under Voltage Protection

* Atua quando a tensão cai abaixo de limites seguros.
* **SEMPRE prefira PSU com UVP funcional.**

## OPP — Over Power Protection

* Atua quando a potência total ultrapassa o limite seguro da plataforma.
* **SEMPRE exija OPP em PC gamer ou workstation.**

## SCP — Short Circuit Protection

* Protege contra curto-circuito.
* **SCP é obrigatória em qualquer PSU recomendada.**

## OTP — Over Temperature Protection

* Atua quando a temperatura interna ultrapassa o limite de projeto.
* **SEMPRE prefira OTP, principalmente em PSUs de alta potência.**

## Proteção de Entrada

* **SEMPRE prefira estágio de entrada com fusível, MOV e filtragem EMI adequada.**
* **NUNCA considere a PSU substituta de DPS instalado corretamente na rede elétrica.**

## Sinalizações de Alerta

| Situação | Resultado |
|---|---|
| **Sem OCP** | **NÃO RECOMENDAR** |
| **Sem OVP** | **NÃO RECOMENDAR** |
| **Sem SCP** | **NÃO RECOMENDAR** |
| **Sem OPP em PC gamer/workstation** | **NÃO RECOMENDAR** |
| **Sem OTP em PSU de alta potência** | **ALERTA GRAVE** |
| **+12 V muito inferior à potência nominal total** | **ALERTA GRAVE** |
| **Cabos PCIe insuficientes** | **INCOMPATÍVEL PARA A CONFIGURAÇÃO** |
| **Adaptador SATA → PCIe para GPU** | **PROIBIDO** |
| **Cabo modular de outra PSU** | **PROIBIDO** |
| **12VHPWR/12V-2x6 parcialmente conectado** | **RISCO ELÉTRICO E TÉRMICO** |
| **Fonte genérica sem testes confiáveis** | **NÃO RECOMENDAR** |
| **Potência nominal não verificável** | **NÃO RECOMENDAR** |

## Ripple e Regulação de Tensão

* **SEMPRE procure testes independentes de ripple e regulação.**
* **NUNCA confunda ripple elétrico com ruído acústico da ventoinha.**
* **NUNCA aprove uma PSU que opere fora das tolerâncias da especificação ATX em testes confiáveis.**
* **SEMPRE verifique estabilidade em +12 V, +5 V e +3,3 V.**

## Temperatura e Ventilação

* **SEMPRE mantenha entrada e saída de ar livres.**
* **NUNCA instale a PSU com entrada de ar obstruída por carpete, tecido ou superfície fechada.**
* **SEMPRE mantenha filtros de poeira limpos.**
* Modo **Zero RPM** não elimina geração de calor.

## Fontes Modulares

* **Full modular:** todos os cabos removíveis.
* **Semi-modular:** parte dos cabos removível.
* **Não modular:** todos os cabos fixos.
* Modularidade **NÃO determina qualidade elétrica**.
* **NUNCA misture cabos modulares entre fontes sem confirmação oficial de pinagem.**

## Regras por Perfil

## PC de Entrada

* GPU até aproximadamente **150 W**.
* CPU até aproximadamente **65 W**.
* **Fonte: 450 W a 550 W de boa qualidade.**
* **NUNCA utilize fonte genérica.**

## PC Gamer Intermediário

* GPU entre aproximadamente **150 W e 250 W**.
* CPU entre aproximadamente **65 W e 125 W**.
* **Fonte: 550 W a 750 W.**
* **SEMPRE priorize plataforma DC-DC e proteções completas.**

## PC Gamer de Alto Desempenho

* GPU entre aproximadamente **250 W e 350 W**.
* CPU entre aproximadamente **105 W e 200 W**.
* **Fonte: 750 W a 1000 W.**
* **SEMPRE priorize ATX 3.x em GPUs modernas.**

## PC High-End / Workstation

* GPU entre aproximadamente **350 W e 450 W ou mais**.
* CPU entre aproximadamente **170 W e 250 W ou mais**.
* **Fonte: 1000 W a 1200 W ou superior conforme cálculo.**
* **SEMPRE exija plataforma de alta qualidade e proteções completas.**
* **PREFIRA ATX 3.1 com 12V-2x6 nativo para GPUs compatíveis.**
* **NUNCA economize na PSU para preservar orçamento de GPU ou CPU.**

## Regra de Seleção Automática por IA

* **1. Identifique o modelo exato da GPU.**
* **2. Obtenha TBP/TGP ou consumo máximo oficial da GPU.**
* **3. Identifique o modelo exato da CPU.**
* **4. Considere consumo máximo realista da CPU em boost.**
* **5. Some 50 W a 150 W para o restante da plataforma conforme os componentes.**
* **6. Aplique margem de segurança de 20% a 30%.**
* **7. Arredonde para a potência comercial imediatamente superior.**
* **8. Verifique potência disponível no +12 V.**
* **9. Verifique quantidade e tipo de conectores.**
* **10. Priorize ATX 3.0/3.1 em sistemas modernos de alto consumo.**
* **11. Confirme OCP, OVP, UVP, OPP, SCP e OTP.**
* **12. Confirme testes de ripple, regulação, eficiência e temperatura.**
* **13. Valide certificações em bancos oficiais.**
* **14. NUNCA aprove uma PSU apenas por marca, potência ou selo.**
* **15. NUNCA reduza a qualidade da PSU para aumentar GPU, CPU, RAM, gabinete ou RGB.**

## Matriz de Aprovação

| Condição | Resultado |
|---|---|
| Potência adequada + 20% a 30% de margem + proteções completas | **APROVADO** |
| Potência adequada + ATX 3.x + GPU moderna de alto consumo | **APROVADO** |
| Potência nominal suficiente + +12 V insuficiente | **REPROVADO** |
| Potência suficiente + conectores insuficientes | **REPROVADO** |
| Potência suficiente + ausência de proteções essenciais | **REPROVADO** |
| Fonte genérica sem testes independentes | **REPROVADO** |
| GPU com 12V-2x6 + PSU ATX 3.1 com cabo nativo | **PREFERENCIAL** |
| GPU de alto consumo + adaptadores SATA/Molex | **PROIBIDO** |
| CPU + GPU próximos de 100% da potência nominal | **REDIMENSIONAR** |
| PSU excessivamente superdimensionada sem necessidade | **EVITAR DESPERDÍCIO** |

## Referências Técnicas

* **Intel — ATX Version 3.x Multi Rail Desktop Platform Power Supply Design Guide.**
* **Intel — ATX12VO Desktop Power Supply Design Guide.**
* **CLEAResult — 80 PLUS Certification Program.**
* **Cybenetics — ETA, LAMBDA e SAFE.**
