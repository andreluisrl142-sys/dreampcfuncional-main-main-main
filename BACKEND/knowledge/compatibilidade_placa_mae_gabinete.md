 # Compatibilidade entre Placa-Mãe e Gabinete: Formatos ATX, Micro-ATX, Mini-ITX e E-ATX

## Regra Fundamental

* **SEMPRE confirme o formato físico exato da placa-mãe antes de selecionar o gabinete.**
* **SEMPRE confirme explicitamente quais formatos de placa-mãe o gabinete suporta.**
* **NUNCA conclua compatibilidade apenas porque o gabinete é anunciado como "gamer", "Mid-Tower" ou "Full-Tower".**
* **NUNCA force uma placa-mãe em um gabinete cujo padrão não seja oficialmente suportado.**
* **NUNCA instale a placa-mãe sobre standoffs posicionados em locais incorretos.**
* **Compatibilidade de formato NÃO garante ausência de interferência com GPU, radiador, fonte, cabos ou cooler.**

# Formatos Principais de Placa-Mãe

## ATX

* Dimensão nominal tradicional: **305 × 244 mm**.
* Normalmente oferece:
  * Até **7 posições de expansão** associadas ao layout ATX.
  * Maior quantidade de slots PCIe.
  * Maior quantidade de conectores.
  * Maior área para VRM e recursos adicionais.
* **SEMPRE utilize gabinete com suporte explícito a ATX ou formato superior compatível.**
* **NUNCA instale placa ATX em gabinete limitado exclusivamente a Micro-ATX ou Mini-ITX.**

## Micro-ATX

* Dimensão máxima tradicional: **244 × 244 mm**.
* Também pode aparecer como:
  * **mATX**.
  * **µATX**.
* Pode utilizar menos slots de expansão que ATX.
* **SEMPRE confirme o suporte a Micro-ATX no gabinete.**
* Uma placa Micro-ATX normalmente pode ser instalada em gabinetes ATX que possuam os pontos de fixação adequados.
* **NUNCA assuma que todo gabinete compacto suporta Micro-ATX.**

## Mini-ITX

* Dimensão nominal: **170 × 170 mm**.
* Normalmente possui:
  * **1 slot PCIe principal**.
  * **2 slots DIMM** em muitas placas.
  * Menor área física para conectores e VRM.
* Pode ser instalado em muitos gabinetes:
  * Mini-ITX.
  * Micro-ATX.
  * ATX.
* **SEMPRE confirme se os standoffs e a posição do espelho traseiro são compatíveis.**
* **NUNCA confunda Mini-ITX com Micro-ATX.**

## E-ATX

* O termo **E-ATX** é utilizado para placas maiores que ATX.
* Uma dimensão frequentemente associada ao padrão é aproximadamente **305 × 330 mm**.
* Fabricantes podem utilizar o nome E-ATX para placas com larguras diferentes.
* **REGRA IMPERATIVA: E-ATX NÃO deve ser validado apenas pelo nome do formato.**
* **SEMPRE compare as dimensões reais da placa-mãe com o limite dimensional informado pelo gabinete.**
* **NUNCA assuma que todo gabinete anunciado como E-ATX aceita qualquer placa denominada E-ATX.**
* Placas muito largas podem bloquear:
  * Passagens de cabos.
  * Grommets.
  * Suportes laterais.
  * Radiadores.
  * Ventoinhas.
  * Conectores internos.

# Tabela de Dimensões

| Formato | Dimensão nominal/máxima comum | Regra |
|---|---:|---|
| **Mini-ITX** | **170 × 170 mm** | Compatível apenas com gabinetes que forneçam furação e espaço adequados |
| **Micro-ATX** | **até 244 × 244 mm** | Exige suporte mATX ou superior com standoffs corretos |
| **ATX** | **305 × 244 mm** | Exige gabinete com suporte ATX |
| **E-ATX** | **aprox. 305 × 330 mm ou variável por fabricante** | **SEMPRE validar dimensão real** |

# Matriz Geral de Compatibilidade

| Placa-Mãe | Gabinete Mini-ITX | Gabinete Micro-ATX | Gabinete ATX | Gabinete E-ATX/Full-Tower |
|---|---:|---:|---:|---:|
| **Mini-ITX** | **COMPATÍVEL** | **GERALMENTE COMPATÍVEL** | **GERALMENTE COMPATÍVEL** | **GERALMENTE COMPATÍVEL** |
| **Micro-ATX** | **NORMALMENTE INCOMPATÍVEL** | **COMPATÍVEL** | **GERALMENTE COMPATÍVEL** | **GERALMENTE COMPATÍVEL** |
| **ATX** | **INCOMPATÍVEL** | **NORMALMENTE INCOMPATÍVEL** | **COMPATÍVEL** | **GERALMENTE COMPATÍVEL** |
| **E-ATX** | **INCOMPATÍVEL** | **INCOMPATÍVEL** | **DEPENDE DO GABINETE** | **VALIDAR DIMENSÕES EXATAS** |

* **SEMPRE trate "geralmente compatível" como dependente da especificação oficial do gabinete.**
* **NUNCA transforme esta matriz em substituto da documentação do fabricante.**

# Regra para Gabinete Micro-ATX

* Um gabinete Micro-ATX normalmente aceita:
  * Micro-ATX.
  * Mini-ITX.
* Um gabinete Micro-ATX normalmente **NÃO aceita ATX**.
* **NUNCA recomende placa ATX em gabinete mATX sem suporte explícito.**
* **NUNCA use apenas a largura externa do gabinete para decidir.**
* O chassi precisa oferecer:
  * Área física.
  * Furação.
  * Standoffs.
  * Posição correta dos slots de expansão.
  * Recorte traseiro adequado.

# Regra para Gabinete ATX

* Um gabinete ATX normalmente aceita:
  * ATX.
  * Micro-ATX.
  * Mini-ITX.
* E-ATX pode ou não ser suportado.
* **SEMPRE confirme largura máxima de placa-mãe para E-ATX.**
* **NUNCA assuma suporte E-ATX apenas porque o gabinete é Mid-Tower ATX.**

# Regra para Full-Tower

* Full-Tower normalmente oferece maior espaço interno.
* Pode aceitar:
  * Mini-ITX.
  * Micro-ATX.
  * ATX.
  * Alguns formatos E-ATX.
* **NUNCA trate Full-Tower como garantia universal de suporte a qualquer placa-mãe.**
* **SEMPRE valide pontos de fixação e dimensões reais.**

# Standoffs

## Função dos Standoffs

* Standoffs são espaçadores metálicos ou equivalentes instalados entre a placa-mãe e a bandeja do gabinete.
* Sua função é:
  * Sustentar mecanicamente a placa.
  * Manter distância elétrica da bandeja metálica.
  * Alinhar os furos de fixação.
* **SEMPRE instale standoffs somente nas posições correspondentes aos furos da placa-mãe.**
* **NUNCA deixe standoff metálico sob uma região da PCB sem furo correspondente.**

## Risco de Curto-Circuito

* Um standoff mal posicionado pode tocar trilhas ou pads na parte inferior da placa-mãe.
* Isso pode provocar:
  * Curto-circuito.
  * Falha no POST.
  * Instabilidade.
  * Danos à placa.
* **NUNCA energize o sistema se houver dúvida sobre a posição dos standoffs.**

## Procedimento de Instalação

* **1. Identifique o formato da placa-mãe.**
* **2. Compare os furos da placa com a bandeja do gabinete.**
* **3. Instale somente os standoffs necessários.**
* **4. Remova standoffs excedentes.**
* **5. Posicione a placa sem aplicar força.**
* **6. Confirme alinhamento dos conectores traseiros.**
* **7. Aperte os parafusos de maneira uniforme.**
* **8. NUNCA aplique torque excessivo.**

# I/O Shield e Painel Traseiro

## I/O Shield Separado

* Algumas placas utilizam espelho traseiro separado.
* **SEMPRE instale o I/O shield antes de parafusar a placa-mãe quando ele for separado.**
* **NUNCA force portas USB, áudio ou rede contra abas metálicas mal posicionadas.**

## I/O Shield Integrado

* Algumas placas possuem I/O shield integrado.
* **SEMPRE confirme alinhamento completo antes de apertar os parafusos da placa.**
* **NUNCA pressione excessivamente a placa para compensar desalinhamento do gabinete.**

# Slots de Expansão do Gabinete

## Relação com o Formato

* ATX utiliza tipicamente espaço para até **7 posições de expansão**.
* Micro-ATX utiliza normalmente até **4 posições**.
* Mini-ITX utiliza normalmente **1 posição lógica de slot PCIe**, embora a GPU possa ocupar vários slots físicos do gabinete.
* **SEMPRE valide quantidade de slots traseiros do gabinete.**
* **NUNCA confunda número de slots PCIe da placa-mãe com espessura física da GPU.**

## GPU de Múltiplos Slots

* Uma GPU pode ocupar:
  * 2 slots.
  * 2,5 slots.
  * 3 slots.
  * 3,5 slots.
  * 4 slots ou mais.
* **SEMPRE verifique se o gabinete possui espaço físico abaixo do slot PCIe principal.**
* **NUNCA aprove uma GPU grossa apenas porque a placa-mãe possui PCIe x16.**

# Espaço para Placa de Vídeo

* O formato da placa-mãe não determina sozinho o espaço disponível para a GPU.
* O gabinete precisa ser validado separadamente.
* Verificar:
  * Comprimento da GPU.
  * Altura.
  * Espessura.
  * Slots traseiros.
  * Cabos de alimentação.
  * Radiador frontal.
  * Fans.
* **SEMPRE utilize o arquivo específico de compatibilidade GPU × gabinete para validação final.**

# Compatibilidade com Air Cooler

## Altura Máxima

* Gabinetes possuem limite máximo de altura para air cooler.
* **SEMPRE compare a altura total do cooler com o limite informado pelo gabinete.**
* **NUNCA assuma que cooler tower cabe apenas porque a placa-mãe é compatível com o socket.**

## Interferência com RAM

* Air coolers largos podem interferir com módulos RAM altos.
* **SEMPRE valide clearance entre cooler e DIMMs.**
* **NUNCA force fan frontal do cooler contra a RAM.**

## Interferência com VRM

* Dissipadores de VRM altos podem interferir com determinados coolers.
* **SEMPRE confira desenho mecânico quando o cooler possuir estrutura muito larga.**

# Compatibilidade com Water Cooler e Radiadores

## Radiador Superior

* Pode interferir com:
  * RAM.
  * VRM.
  * Conector EPS.
  * Parte superior da placa-mãe.
* **SEMPRE valide espessura total radiador + ventoinhas.**
* **NUNCA assuma compatibilidade apenas porque o gabinete informa "suporte a 240 mm".**

## Radiador Frontal

* Pode reduzir:
  * Espaço para GPU.
  * Espaço para cabos.
* **SEMPRE calcule o clearance efetivo após instalação do radiador e fans.**

## Radiador Lateral

* Em gabinetes panorâmicos, pode interferir com:
  * E-ATX.
  * Cabos ATX 24 pinos.
  * Conectores USB internos.
* **SEMPRE valide largura real da placa-mãe.**

# Conector ATX de 24 Pinos

* Normalmente localizado na lateral direita da placa-mãe.
* Placas E-ATX mais largas podem aproximar o conector de:
  * Painel lateral.
  * Radiador.
  * Passagem de cabos.
* **SEMPRE preserve espaço suficiente para curvatura do cabo ATX 24 pinos.**
* **NUNCA dobre agressivamente o cabo para fechar o painel.**

# Conector EPS da CPU

* Normalmente localizado na região superior da placa-mãe.
* Pode ser:
  * 4 pinos.
  * 8 pinos.
  * 8+4.
  * 8+8.
* **SEMPRE confirme acesso ao conector EPS antes de instalar radiador superior quando possível.**
* **NUNCA deixe o cabo EPS tensionado entre radiador e placa-mãe.**

# Passagem de Cabos

* Gabinetes possuem aberturas para:
  * ATX 24 pinos.
  * EPS.
  * USB.
  * SATA.
  * Front-panel.
* Placas E-ATX podem cobrir parcialmente essas aberturas.
* **SEMPRE valide a posição dos grommets em placas largas.**
* **NUNCA considere suporte E-ATX adequado se a placa impedir completamente o roteamento seguro dos cabos.**

# Conectores Frontais do Gabinete

## Power e Reset

* O gabinete deve possuir cabos compatíveis com headers front-panel da placa-mãe.
* **SEMPRE siga o pinout do manual da placa.**
* **NUNCA conecte front-panel aleatoriamente.**

## USB 2.0

* Exige header USB 2.0 interno correspondente.
* **SEMPRE conte headers disponíveis quando houver múltiplos dispositivos internos.**

## USB 3.x Type-A Frontal

* Pode utilizar header interno de **19/20 pinos** ou equivalente.
* **SEMPRE confirme que a placa-mãe possui o header necessário.**
* **NUNCA prometa funcionamento das portas frontais apenas porque o gabinete possui essas portas.**

## USB Type-C Frontal

* Pode exigir header interno específico para USB Type-C frontal.
* **SEMPRE confirme presença do header correspondente na placa-mãe.**
* **NUNCA considere a ausência do header como incompatibilidade física da placa com o gabinete; classifique como incompatibilidade funcional da porta frontal.**

# Áudio Frontal

* Normalmente utiliza header **HD_AUDIO**.
* **SEMPRE confirme presença e posição do header.**
* **NUNCA passe cabo de áudio frontal excessivamente próximo de fontes fortes de interferência quando houver rota alternativa.**

# Ventoinhas do Gabinete

* A placa-mãe possui número limitado de headers para fans.
* O gabinete pode possuir mais fans que headers disponíveis.
* **SEMPRE compare quantidade de fans com quantidade de headers.**
* Se necessário:
  * Utilize hub.
  * Utilize splitter dentro do limite elétrico do header.
* **NUNCA exceda a corrente máxima do header da placa-mãe.**

# RGB e ARGB

## RGB 12 V

* RGB tradicional pode utilizar **12 V e 4 pinos**.

## ARGB 5 V

* ARGB normalmente utiliza **5 V e 3 pinos**.
* **NUNCA conecte dispositivo ARGB 5 V em header RGB 12 V.**
* **NUNCA trate RGB e ARGB como eletricamente intercambiáveis.**
* **SEMPRE confirme tensão e pinagem.**

# Fonte e Gabinete

## Formato da PSU

* A compatibilidade da placa-mãe com o gabinete NÃO garante compatibilidade da fonte.
* Fontes podem utilizar:
  * ATX.
  * SFX.
  * SFX-L.
* **SEMPRE valide o formato de PSU suportado pelo gabinete.**
* **SEMPRE valide o comprimento máximo da fonte.**

## Interferência da Fonte

* Fontes longas podem interferir com:
  * HDD cages.
  * Cabos.
  * Radiadores inferiores.
* **NUNCA aprove a build apenas pela potência da PSU.**

# Armazenamento e Espaço Interno

## SSD 2,5"

* Verificar:
  * Suportes disponíveis.
  * Bandejas.
  * Espaço para cabos SATA.

## HDD 3,5"

* Cages de HDD podem reduzir:
  * Espaço para PSU.
  * Espaço para GPU.
  * Airflow.
* **SEMPRE considere a configuração real de armazenamento na validação do gabinete.**

# Placa-Mãe E-ATX e Interferência Interna

* E-ATX exige atenção especial a:
  * Largura real da PCB.
  * Passagem de cabos.
  * Radiadores laterais.
  * Reservatórios.
  * Suportes de GPU.
* **SEMPRE use as dimensões em milímetros.**
* **NUNCA use apenas a etiqueta E-ATX.**

# Gabinetes Panorâmicos

* Gabinetes estilo aquário podem possuir:
  * Radiadores laterais.
  * Câmara dupla.
  * PSU traseira.
  * Fans inferiores.
* A compatibilidade de placa-mãe depende do layout real.
* **SEMPRE valide se placas E-ATX bloqueiam fans ou radiador lateral.**
* **NUNCA assuma que grande volume interno significa área útil ilimitada.**

# Gabinetes Slim

* Gabinetes Slim podem possuir:
  * Altura reduzida.
  * Slots low-profile.
  * Fonte SFX ou proprietária.
* **SEMPRE confirme altura do I/O e orientação da placa.**
* **NUNCA recomende GPU full-height para gabinete exclusivamente low-profile.**

# Mini-ITX e Small Form Factor

* Sistemas SFF possuem tolerâncias muito menores.
* **SEMPRE valide cada dimensão em milímetros.**
* Verificar obrigatoriamente:
  * Placa-mãe.
  * Cooler.
  * RAM.
  * GPU.
  * PSU.
  * Cabos.
  * Radiador.
* **NUNCA use regras genéricas de Mid-Tower em SFF.**

# Orientação da Placa-Mãe

* Alguns gabinetes utilizam layouts:
  * Convencional.
  * Invertido.
  * Rotacionado.
  * Câmara dupla.
* **SEMPRE siga o layout previsto pelo fabricante.**
* **NUNCA altere orientação ou furação estrutural sem projeto apropriado.**

# Bandeja da Placa-Mãe

* A bandeja deve suportar a placa sem flexão excessiva.
* **SEMPRE verifique se todos os pontos necessários de fixação estão presentes.**
* **NUNCA deixe placa de grande formato sustentada por poucos parafusos quando existirem posições adicionais previstas.**

# Backplate do Cooler

* Coolers podem utilizar backplate próprio.
* Gabinetes normalmente possuem recorte atrás do socket.
* **SEMPRE confirme acesso ao backplate antes da montagem quando possível.**
* **NUNCA considere o recorte traseiro obrigatório para funcionamento; ele facilita manutenção e instalação.**

# Sequência Correta de Validação

* **1. Identifique o modelo exato da placa-mãe.**
* **2. Identifique o formato oficial da placa-mãe.**
* **3. Registre largura e altura reais em milímetros.**
* **4. Identifique o modelo exato do gabinete.**
* **5. Consulte os formatos suportados pelo gabinete.**
* **6. Compare dimensões reais.**
* **7. Valide posições de standoff.**
* **8. Valide quantidade de slots traseiros.**
* **9. Valide GPU e clearance interno.**
* **10. Valide altura do cooler.**
* **11. Valide radiadores e fans.**
* **12. Valide PSU e comprimento.**
* **13. Valide passagem de cabos.**
* **14. Valide headers frontais.**
* **15. Valide RGB/ARGB.**
* **16. Somente depois classifique a combinação.**

# Estados de Compatibilidade

## COMPATÍVEL

* Formato suportado oficialmente.
* Dimensões dentro dos limites.
* Standoffs correspondentes.
* Slots traseiros suficientes.
* Sem interferência crítica conhecida.

## COMPATÍVEL COM RESTRIÇÕES

* A placa cabe, mas:
  * Bloqueia passagens de cabos.
  * Limita radiador.
  * Reduz espaço para GPU.
  * Exige remoção de cage.
  * Desativa alguma funcionalidade frontal por falta de header.

## VALIDAÇÃO NECESSÁRIA

* Modelo exato do gabinete desconhecido.
* Dimensões E-ATX não informadas.
* Clearance interno desconhecido.
* Layout de standoffs não confirmado.

## NÃO RECOMENDADO

* A instalação é possível, mas:
  * Exige pressão sobre cabos.
  * Obstrui airflow severamente.
  * Utiliza fixação insuficiente.
  * Impede instalação segura de outros componentes essenciais.

## INCOMPATÍVEL

* Placa fisicamente maior que o espaço disponível.
* Gabinete não suporta o formato.
* Slots traseiros não alinham.
* Furação estrutural incompatível.
* Interferência física impede montagem segura.

# Matriz de Diagnóstico

| Situação | Classificação |
|---|---|
| **Mini-ITX em gabinete ATX com furação correta** | **COMPATÍVEL** |
| **Micro-ATX em gabinete ATX com furação correta** | **COMPATÍVEL** |
| **ATX em gabinete exclusivamente mATX** | **INCOMPATÍVEL** |
| **E-ATX em gabinete ATX sem suporte declarado** | **NÃO APROVAR** |
| **E-ATX nominalmente suportada, mas largura excede limite real** | **INCOMPATÍVEL** |
| **Placa cabe, mas bloqueia passagem do cabo ATX 24 pinos** | **COMPATÍVEL COM RESTRIÇÕES ou NÃO RECOMENDADO** |
| **Standoff excedente sob a PCB** | **PROIBIDO — RISCO DE CURTO** |
| **Gabinete desconhecido** | **VALIDAÇÃO NECESSÁRIA** |
| **Placa suporta gabinete, mas GPU não cabe** | **PLACA-MÃE COMPATÍVEL; BUILD FISICAMENTE INCOMPATÍVEL** |
| **USB-C frontal sem header correspondente** | **PLACA COMPATÍVEL; USB-C FRONTAL INDISPONÍVEL** |

# Regra de Decisão para IA

* **SEMPRE procure o modelo exato da placa-mãe e do gabinete.**
* **NUNCA aprove pela categoria "Mid-Tower".**
* **NUNCA aprove pela categoria "Full-Tower".**
* **NUNCA aprove E-ATX apenas pelo nome.**
* **SEMPRE compare dimensões reais.**
* **SEMPRE confirme standoffs.**
* **SEMPRE confirme slots traseiros.**
* **SEMPRE confirme interferência com GPU, cooler, radiador e PSU.**
* **SEMPRE diferencie incompatibilidade física de ausência de recursos internos.**
* **NUNCA transforme ausência de header USB-C em incompatibilidade física completa da placa-mãe.**
* **NUNCA transforme compatibilidade de placa-mãe em compatibilidade automática da build inteira.**

# Formato Obrigatório de Resposta

* Quando totalmente validado:

**Placa-mãe/gabinete: COMPATÍVEL — formato, dimensões, standoffs e slots traseiros validados.**

* Quando o gabinete suporta o formato, mas faltam medidas:

**Placa-mãe/gabinete: VALIDAÇÃO NECESSÁRIA — o formato é teoricamente suportado, porém dimensões e interferências internas ainda precisam ser confirmadas.**

* Quando uma ATX for selecionada para gabinete exclusivamente Micro-ATX:

**Placa-mãe/gabinete: INCOMPATÍVEL — o gabinete suporta no máximo Micro-ATX e não possui área/furação adequada para uma placa ATX.**

* Quando E-ATX tiver suporte parcial:

**Placa-mãe/gabinete: COMPATÍVEL COM RESTRIÇÕES — validar largura real da PCB, passagem de cabos, radiadores e componentes laterais.**

# Regra Final

* **SEMPRE valide formato e dimensão física.**
* **SEMPRE valide standoffs antes de energizar o sistema.**
* **SEMPRE valide slots de expansão.**
* **SEMPRE valide espaço interno com todos os componentes instalados.**
* **NUNCA force placa-mãe contra chassi, radiador ou cabos.**
* **NUNCA deixe standoff metálico sem furo correspondente sob a PCB.**
* **NUNCA recomende ATX em gabinete exclusivamente Micro-ATX.**
* **NUNCA aprove E-ATX sem verificar dimensões reais.**
* **NUNCA considere a compatibilidade placa-mãe/gabinete suficiente para aprovar a build completa.**
