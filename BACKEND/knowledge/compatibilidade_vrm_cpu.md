# Compatibilidade de VRM de Placa-Mãe e Consumo de Processadores

## O que é o VRM e a importância do Dissipador de Calor

* **VRM significa Voltage Regulator Module.**
* O VRM converte a tensão fornecida pela fonte em tensões muito menores e estáveis para a CPU.
* **SEMPRE considere o VRM como parte crítica da compatibilidade elétrica entre processador e placa-mãe.**
* **NUNCA avalie compatibilidade apenas pelo soquete.**
* Uma CPU pode encaixar fisicamente e iniciar normalmente, mas ainda ser inadequada para o VRM da placa.
* O VRM é composto principalmente por **controlador PWM, fases de alimentação, MOSFETs ou power stages, indutores e capacitores**.
* Quanto maior o consumo da CPU, maior será a corrente exigida do VRM.
* Quanto maior a corrente, maior será a geração de calor nos componentes do VRM.
* **SEMPRE priorize placas com dissipadores robustos sobre o VRM para CPUs de médio e alto consumo.**
* **NUNCA recomende CPU de alto consumo em placa com VRM simples e sem dissipador adequado sem validar testes térmicos confiáveis.**

## Dissipador de Calor do VRM

* O dissipador reduz a temperatura dos MOSFETs e power stages.
* **SEMPRE considere dissipadores grandes e com boa área de contato como vantagem para cargas prolongadas.**
* **NUNCA confunda quantidade de metal decorativo com capacidade real de dissipação.**
* O dissipador deve possuir contato térmico adequado com os componentes por meio de **thermal pads**.
* Placas sem dissipador no VRM devem ser tratadas como soluções para CPUs de baixo consumo, salvo validação técnica específica.
* **SEMPRE considere fluxo de ar do gabinete.**
* Um VRM forte pode superaquecer em gabinete sem ventilação adequada.
* **NUNCA recomende overclock em VRM sem dissipação suficiente.**

## Regra Fundamental de Dimensionamento

* **Soquete compatível NÃO significa VRM adequado.**
* **Chipset NÃO determina sozinho a qualidade do VRM.**
* Existem placas B550, B650, B760 e até Z790 com projetos de VRM muito diferentes entre si.
* **SEMPRE avalie o modelo exato da placa-mãe.**
* **SEMPRE considere potência real em carga, corrente, limites de potência e comportamento térmico da CPU.**
* **NUNCA use somente o TDP nominal como medida absoluta de consumo.**
* CPUs modernas podem consumir significativamente mais que o TDP ou Processor Base Power durante boost.
* Para Intel, considere também **Processor Base Power, Maximum Turbo Power, PL1 e PL2 quando aplicáveis**.
* Para AMD, considere também **PPT, comportamento de boost, PBO e limites definidos pela plataforma**.

## Categorias de Placas-Mãe por Construção do VRM

### Entrada

* Normalmente utiliza menor número de fases efetivas ou componentes de menor capacidade.
* Pode utilizar MOSFETs discretos em vez de power stages integrados.
* Pode possuir dissipadores pequenos ou nenhum dissipador sobre parte do VRM.
* É projetada principalmente para CPUs de baixo ou médio consumo.
* **SEMPRE prefira CPUs de aproximadamente 35 W a 65 W nesta categoria.**
* CPUs de 65 W com boost agressivo exigem validação térmica.
* **NUNCA recomende automaticamente Ryzen 9, Core i9 ou CPUs desbloqueadas de alto consumo em VRM de entrada.**
* **NUNCA recomende overclock de CPU em VRM de entrada.**
* **NUNCA classifique uma placa como adequada apenas porque o fabricante lista a CPU como suportada.**

### Intermediária

* Normalmente possui maior número de fases, componentes de melhor qualidade e dissipadores maiores.
* Pode utilizar power stages integrados de maior corrente.
* É indicada para CPUs de médio e alto desempenho quando corretamente dimensionada.
* **SEMPRE considere esta categoria como ponto mínimo recomendado para Ryzen 7 e Core i7 de maior consumo.**
* CPUs Ryzen 9 e Core i9 podem ser usadas somente quando o VRM específico possuir capacidade térmica e elétrica comprovada.
* **SEMPRE valide testes térmicos antes de recomendar CPUs acima de aproximadamente 125 W de consumo sustentado.**
* **NUNCA presuma que toda B550, B650 ou B760 possui VRM intermediário forte.**

### Topo de Linha

* Normalmente utiliza várias fases de alimentação com power stages de alta corrente.
* Possui dissipadores grandes, heatpipes ou blocos térmicos de maior massa.
* É projetada para CPUs de alto consumo, cargas prolongadas e, em muitos casos, overclock.
* **SEMPRE priorize esta categoria para Core i9, Ryzen 9 de alto consumo e overclock pesado.**
* **SEMPRE utilize refrigeração adequada no gabinete mesmo em placas topo de linha.**
* **NUNCA assuma que uma placa topo de linha elimina limites térmicos da CPU.**

## Referência de Construção por Fases

| Categoria | Construção típica do VRM | Dissipação típica | Uso recomendado |
|---|---|---|---|
| **Entrada** | Projeto simples, poucas fases efetivas ou componentes básicos | Pequena ou inexistente | CPUs de baixo consumo e uso comum |
| **Intermediária** | Mais fases, melhor distribuição de corrente e componentes superiores | Dissipadores médios ou grandes | Ryzen 5/7, Core i5/i7 e algumas CPUs de alto consumo |
| **Topo de Linha** | Muitas fases, power stages de alta corrente e maior margem elétrica | Dissipadores robustos, heatpipes ou blocos maiores | Ryzen 9, Core i9, cargas pesadas e overclock |

## Regras sobre Quantidade de Fases

* **NUNCA determine a qualidade do VRM apenas pelo número anunciado de fases.**
* Uma placa com mais fases pode utilizar componentes inferiores a outra com menos fases.
* Algumas placas utilizam **doublers** ou fases paralelas.
* Algumas fabricantes anunciam número total de fases incluindo alimentação de SoC, iGPU e outros trilhos.
* **SEMPRE considere amperagem dos power stages, controlador, temperatura e dissipação.**
* **SEMPRE prefira análise elétrica e térmica real ao marketing de número de fases.**

## Correspondência por Faixa de Consumo

| Classe de CPU | Consumo de referência | VRM mínimo recomendado | Regra |
|---|---:|---|---|
| **Baixo consumo** | Até aproximadamente 65 W | Entrada | **Compatível quando o fabricante oferece suporte e o VRM possui refrigeração adequada** |
| **Médio consumo** | Aproximadamente 65 W a 105 W | Entrada robusta ou Intermediária | **Preferir VRM intermediário** |
| **Alto consumo** | Aproximadamente 105 W a 125 W | Intermediária | **Evitar placas de entrada** |
| **Muito alto consumo** | Acima de 125 W sustentados ou boost elevado | Intermediária forte ou Topo de Linha | **Validar capacidade elétrica, dissipação e testes térmicos** |
| **Extremo / overclock** | Acima de 200 W em carga ou limites liberados | Topo de Linha | **NUNCA utilizar VRM de entrada** |

## CPUs de 65 W

* Exemplos típicos incluem diversos **Ryzen 5**, **Core i5 não-K** e CPUs equivalentes.
* **SEMPRE considere placas de entrada aceitáveis quando o fabricante suporta a CPU e o VRM permanece dentro de temperaturas seguras.**
* A520 e H610 podem ser adequadas para CPUs de 65 W dependendo do modelo específico.
* B550, B650 e B760 normalmente oferecem maior margem elétrica.
* **NUNCA presuma que 65 W significa consumo máximo absoluto.**
* Boost automático pode elevar o consumo acima do valor nominal.

## CPUs de 105 W

* Exemplos incluem diversos Ryzen 7 e Ryzen 9 de determinadas gerações.
* **SEMPRE prefira placa intermediária com dissipador de VRM.**
* B550 e B650 de boa construção são normalmente adequadas.
* **EVITE A520 com VRM básico para carga contínua em CPUs de 105 W.**
* **NUNCA recomende placa sem dissipador de VRM para uso pesado sem validação térmica.**

## CPUs de 120 W a 125 W

* Exemplos incluem CPUs como **Ryzen 7 7800X3D** na classe nominal de 120 W e processadores Intel série K com Processor Base Power de 125 W.
* **SEMPRE utilize placa intermediária forte ou superior.**
* **SEMPRE considere consumo real durante boost.**
* B650 e B760 de boa construção podem ser adequadas.
* Z790 é frequentemente indicada para CPUs Intel K de alto consumo.
* **NUNCA trate 125 W como limite máximo de um Core i7 ou Core i9 desbloqueado.**

## CPUs Acima de 125 W

* Exemplos incluem **Ryzen 9 de TDP elevado**, **Core i7 K**, **Core i9 K** e CPUs operando com limites de potência liberados.
* **SEMPRE priorize VRM intermediário forte ou topo de linha.**
* **SEMPRE verifique testes de temperatura do VRM sob carga prolongada.**
* **SEMPRE utilize dissipadores robustos e fluxo de ar adequado.**
* **NUNCA recomende H610 básico para Core i9 de alto consumo.**
* **NUNCA recomende A520 básico para Ryzen 9 de alto consumo.**
* **NUNCA recomende overclock em placa com VRM incapaz de sustentar a corrente necessária.**

## Correspondência por Família AMD Ryzen

| Família | Exemplo de uso | Categoria mínima recomendada |
|---|---|---|
| **Ryzen 5 de 65 W** | Jogos, uso geral e produtividade moderada | Entrada de boa construção |
| **Ryzen 5 de maior consumo** | Boost elevado, PBO ou carga prolongada | Intermediária |
| **Ryzen 7 de 65 W a 105 W** | Jogos e produtividade | Intermediária |
| **Ryzen 7 X3D** | Jogos de alto desempenho | Intermediária de boa construção |
| **Ryzen 9** | Renderização, compilação, produção e cargas pesadas | Intermediária forte ou Topo de Linha |
| **Ryzen 9 com PBO/limites elevados** | Carga pesada e ajuste de potência | Topo de Linha |

## Correspondência por Família Intel Core

| Família | Exemplo de uso | Categoria mínima recomendada |
|---|---|---|
| **Core i5 não-K** | Jogos e uso geral | Entrada robusta ou Intermediária |
| **Core i5 K/KF** | Jogos de alto desempenho e cargas elevadas | Intermediária forte |
| **Core i7 não-K** | Jogos e produtividade | Intermediária |
| **Core i7 K/KF** | Cargas pesadas e boost elevado | Intermediária forte ou Topo de Linha |
| **Core i9** | Renderização, criação e cargas prolongadas | Topo de Linha |
| **Core i9 K/KF com limites liberados** | Consumo extremo | **Topo de Linha obrigatório** |

## Exemplos Práticos AMD A520

* A520 é um chipset de entrada da plataforma AM4.
* **SEMPRE trate placas A520 como categoria variável de VRM; verifique o modelo exato.**
* Ryzen 3 e Ryzen 5 de 65 W normalmente são combinações adequadas em placas A520 bem construídas.
* Ryzen 7 de baixo ou médio consumo pode funcionar em modelos específicos.
* **EVITE Ryzen 9 em A520 de VRM simples.**
* **NUNCA recomende Ryzen 9 em A520 sem análise do VRM e da lista oficial de suporte.**
* **NUNCA recomende overclock de CPU em A520.**

## Exemplos Práticos AMD B550

* B550 pertence ao segmento intermediário AM4.
* Ryzen 5 e Ryzen 7 normalmente são combinações adequadas em placas B550 bem construídas.
* Ryzen 9 pode ser adequado em B550 de VRM robusto.
* **SEMPRE diferencie uma B550 básica de uma B550 com power stages e dissipadores superiores.**
* **NUNCA aprove Ryzen 9 automaticamente apenas por a placa utilizar chipset B550.**

## Exemplos Práticos AMD B650

* B650 pertence ao segmento intermediário AM5.
* Ryzen 5 e Ryzen 7 normalmente são adequados em placas B650 de boa construção.
* Ryzen 9 pode ser adequado em modelos B650 com VRM forte.
* **SEMPRE validar dissipação e capacidade dos power stages para Ryzen 9.**
* **NUNCA classifique todas as B650 como equivalentes.**
* B650 de entrada pode possuir VRM significativamente mais simples que modelos B650 premium.

## Exemplos Práticos Intel H610

* H610 é um chipset de entrada para LGA1700.
* Core i3 e Core i5 não-K de consumo moderado são os pares mais seguros.
* **SEMPRE prefira CPUs de baixo consumo em H610 básica.**
* **EVITE Core i7 de alto consumo em placas H610 com VRM simples.**
* **NUNCA recomende Core i9 K/KF em H610 básica.**
* **NUNCA use H610 como plataforma para overclock de CPU.**
* Mesmo quando a BIOS suporta Core i9, a placa pode limitar potência ou sofrer com temperatura elevada do VRM.

## Exemplos Práticos Intel B760

* B760 pertence ao segmento intermediário LGA1700.
* Core i5 e Core i7 normalmente são adequados em placas B760 de boa construção.
* Core i9 pode funcionar em determinados modelos B760 com VRM robusto.
* **SEMPRE verifique capacidade térmica e limites de potência antes de recomendar Core i9 em B760.**
* **NUNCA presuma que toda B760 suporta carga máxima de Core i9 sem limitação.**
* Placas B760 premium podem possuir VRM superior ao de placas Z790 básicas.

## Exemplos Práticos Intel Z790

* Z790 pertence ao segmento de alto desempenho LGA1700.
* É normalmente utilizado com Core i5 K, Core i7 K e Core i9 K.
* **SEMPRE prefira Z790 de VRM robusto para Core i9 em carga pesada.**
* **NUNCA presuma que toda Z790 possui VRM de topo de linha.**
* Modelos Z790 básicos podem possuir menor capacidade térmica que modelos intermediários ou premium.
* **SEMPRE valide o modelo específico antes de liberar limites de potência.**

## Exemplos de Correspondência

| CPU | Classe aproximada | Placa recomendada | Regra |
|---|---|---|---|
| **Ryzen 5 5600** | 65 W | A520 robusta, B550 | **Compatível normalmente** |
| **Ryzen 7 5700X** | 65 W | B550 | **Preferível usar VRM intermediário** |
| **Ryzen 7 5800X** | 105 W | B550 robusta | **Evitar VRM básico sem dissipação** |
| **Ryzen 9 5900X** | 105 W | B550 robusta ou X570 | **Validar VRM e fluxo de ar** |
| **Ryzen 5 7600** | 65 W | B650 | **Compatível normalmente** |
| **Ryzen 7 7800X3D** | 120 W nominal | B650 robusta ou superior | **Priorizar dissipação adequada** |
| **Ryzen 9 7950X** | 170 W nominal | B650 forte, X670/X670E ou superior | **Não usar VRM de entrada** |
| **Core i5-12400F** | 65 W base | H610 robusta ou B760 | **Compatível normalmente** |
| **Core i5-13600K** | 125 W base, boost superior | B760 robusta ou Z790 | **Priorizar VRM intermediário forte** |
| **Core i7-13700K** | 125 W base, boost elevado | B760 forte ou Z790 | **Validar potência sustentada** |
| **Core i7-14700K** | 125 W base, boost elevado | Z790 ou B760 robusta | **Preferir VRM forte** |
| **Core i9-13900K** | 125 W base, turbo muito superior | Z790 robusta | **Topo de linha recomendado** |
| **Core i9-14900K** | 125 W base, turbo muito superior | Z790 robusta | **Topo de linha recomendado** |

## Alertas de Segurança

### Thermal Throttling do VRM

* Quando o VRM atinge temperatura excessiva, a placa pode reduzir a potência entregue à CPU.
* Isso pode reduzir frequência, desempenho e estabilidade.
* **SEMPRE trate throttling de VRM como sinal de dimensionamento inadequado ou refrigeração insuficiente.**
* **NUNCA ignore temperaturas elevadas do VRM em cargas prolongadas.**
* A CPU pode apresentar desempenho abaixo do esperado mesmo sem atingir sua própria temperatura limite.

### Limitação de Potência

* Placas de entrada podem limitar automaticamente PL1, PL2, PPT ou outros limites de potência.
* Uma CPU potente pode funcionar, porém sem atingir o desempenho esperado.
* **NUNCA classifique uma combinação como ideal apenas porque o sistema inicializa.**
* **SEMPRE diferencie compatibilidade de funcionamento e adequação para desempenho máximo.**

### Superaquecimento

* VRM sobrecarregado pode operar em temperaturas muito elevadas.
* Isso reduz margem térmica e pode diminuir a vida útil dos componentes.
* **SEMPRE mantenha fluxo de ar sobre a região do VRM.**
* **NUNCA utilize gabinete totalmente fechado ou sem circulação adequada com CPU de alto consumo.**

### Instabilidade

* VRM inadequado pode causar redução de clock, travamentos, reinicializações ou desligamentos sob carga.
* **SEMPRE investigue alimentação e temperatura do VRM quando o sistema falhar apenas em cargas pesadas.**
* **NUNCA aumente limites de potência antes de confirmar capacidade da placa-mãe.**

### Overclock

* Overclock aumenta consumo e corrente.
* **SEMPRE utilize placa desenvolvida para overclock quando pretender elevar potência ou tensão.**
* **NUNCA realize overclock pesado em placa de entrada.**
* **NUNCA aumente tensão da CPU sem conhecer os limites térmicos e elétricos da plataforma.**

## Classificação Estrita para IA

| Condição | Classificação |
|---|---|
| Soquete correto + CPU de baixo consumo + VRM adequado | **COMPATÍVEL** |
| Soquete correto + CPU média + VRM intermediário | **COMPATÍVEL** |
| Soquete correto + CPU forte + VRM robusto | **COMPATÍVEL** |
| Soquete correto + CPU forte + VRM fraco | **COMPATÍVEL FISICAMENTE, MAS NÃO RECOMENDADO** |
| Soquete correto + VRM sem dissipador + CPU de alto consumo | **NÃO RECOMENDAR** |
| Core i9 + H610 básica | **NÃO RECOMENDAR** |
| Ryzen 9 + A520 básica | **NÃO RECOMENDAR** |
| Core i9 + Z790 robusta | **RECOMENDADO** |
| Ryzen 9 + B650 robusta | **COMPATÍVEL, VALIDAR VRM** |
| Ryzen 9 + placa topo de linha AM5 | **RECOMENDADO** |
| CPU desbloqueada + VRM de entrada | **NÃO RECOMENDAR PARA OVERCLOCK** |

## Regra de Decisão para IA

* **1. Confirme o soquete da CPU e da placa-mãe.**
* **2. Confirme se a BIOS suporta o processador.**
* **3. Identifique TDP, Processor Base Power ou classe nominal de potência da CPU.**
* **4. Verifique consumo máximo ou típico em boost.**
* **5. Identifique o projeto de VRM da placa-mãe.**
* **6. Verifique quantidade e tipo de fases, power stages e capacidade de corrente.**
* **7. Verifique presença e tamanho dos dissipadores do VRM.**
* **8. Verifique testes térmicos do modelo quando a CPU for de alto consumo.**
* **9. Verifique fluxo de ar esperado no gabinete.**
* **10. Classifique como compatível, compatível com restrições ou não recomendado.**
* **11. NUNCA use apenas o chipset como critério final.**
* **12. NUNCA recomende CPU de alto consumo em VRM fraco apenas porque a placa lista suporte oficial.**
