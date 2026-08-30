# Termodinâmica de Resfriamento de CPUs: Diretrizes Técnicas de Air Coolers e Water Coolers

## Mecânica Térmica do Air Cooler — Dissipação por Mudança de Fase

## Caminho Térmico

* O calor segue o caminho **CPU → IHS → base do cooler → heatpipes → aletas → ar ambiente**.
* **SEMPRE minimize a resistência térmica entre cada interface.**
* **NUNCA instale um cooler sem remover a película protetora da base quando existir.**
* **SEMPRE aplique pressão de montagem uniforme sobre o IHS.**
* **NUNCA utilize pasta térmica em excesso a ponto de comprometer o contato mecânico.**

## Heatpipes

* Heatpipes são tubos metálicos selados contendo:
  * Fluido de trabalho.
  * Estrutura capilar interna.
  * Região de evaporação.
  * Região de condensação.
* O fluido evapora na região aquecida próxima à CPU.
* O vapor se desloca para a região fria.
* O vapor condensa próximo às aletas.
* O líquido retorna por capilaridade através da estrutura interna.
* **SEMPRE trate o heatpipe como dispositivo de transporte de calor por mudança de fase.**
* **NUNCA descreva heatpipe como simples tubo sólido de cobre.**

## Capilaridade

* A estrutura interna do heatpipe pode utilizar:
  * Pó sinterizado.
  * Malha metálica.
  * Sulcos internos.
* Essa estrutura gera força capilar para retornar o fluido condensado.
* **SEMPRE considere orientação e geometria do heatpipe no desempenho real.**
* **NUNCA assuma desempenho idêntico em qualquer orientação física.**

## Evaporação e Condensação

* Na região quente:
  * O fluido absorve calor.
  * Ocorre evaporação.
* Na região fria:
  * O vapor libera calor.
  * Ocorre condensação.
* **SEMPRE associe o transporte principal de energia ao calor latente de mudança de fase.**
* **NUNCA confunda esse mecanismo com circulação forçada por bomba.**

## Número de Heatpipes

* Mais heatpipes aumentam a capacidade potencial de transporte de calor.
* A eficiência real depende de:
  * Diâmetro.
  * Material.
  * Qualidade do wick.
  * Contato com a base.
  * Distribuição sobre o IHS.
  * Área de aletas.
* **NUNCA compare air coolers apenas pelo número de heatpipes.**

## 4 Heatpipes

* Indicado normalmente para:
  * CPUs de entrada.
  * CPUs de médio consumo.
* Pode atender adequadamente cargas de aproximadamente **65 W a 125 W**, dependendo da construção.
* **SEMPRE valide temperatura real em carga prolongada.**

## 6 Heatpipes

* Oferece maior capacidade de transporte térmico.
* É comum em air coolers intermediários e high-end.
* Pode atender cargas de aproximadamente **100 W a 180 W ou mais**, dependendo da área de dissipação e ventilação.
* **SEMPRE priorize 6 heatpipes ou construção equivalente em CPUs de alto boost.**

## 8 Heatpipes

* Normalmente utilizado em torres de alto desempenho.
* Aumenta a área efetiva de transferência e a distribuição de calor.
* Pode atender cargas acima de **180 W** em projetos robustos.
* **NUNCA assuma que 8 heatpipes garantem desempenho superior a um projeto de 6 heatpipes bem otimizado.**

## Base do Air Cooler

* A base pode utilizar:
  * Cobre maciço.
  * Cobre niquelado.
  * Heatpipes em contato direto.
* **SEMPRE priorize contato uniforme com o IHS.**
* **NUNCA aceite superfície deformada ou montagem com folga.**

## Aletas de Alumínio

* Aletas aumentam a área de contato com o ar.
* Maior densidade de aletas exige maior pressão estática da ventoinha.
* **SEMPRE combine densidade de aletas com ventoinha adequada.**
* **NUNCA utilize fan de baixo desempenho em torre extremamente densa esperando dissipação máxima.**

## Pressão Estática

* Pressão estática indica a capacidade da ventoinha de vencer resistência ao fluxo.
* É crítica em:
  * Heatsinks densos.
  * Radiadores.
  * Filtros restritivos.
* Unidade comum: **mmH₂O**.
* **SEMPRE priorize fans de maior pressão estática em aletas densas.**
* **NUNCA use apenas CFM como métrica para escolher fan de heatsink.**

## Fluxo de Ar

* CFM indica volume de ar movimentado.
* Um fan pode possuir alto CFM em fluxo livre e baixo desempenho sob restrição.
* **SEMPRE avalie CFM e pressão estática em conjunto.**
* **NUNCA compare fans apenas por RPM.**

## Configuração Push/Pull

* Push/Pull utiliza duas ventoinhas em lados opostos do dissipador.
* Pode aumentar fluxo efetivo através das aletas.
* O ganho depende da restrição do cooler.
* **NUNCA espere ganho proporcional de 100% por adicionar a segunda fan.**
* **SEMPRE considere ruído e espaço físico.**

## Mecânica Térmica do Water Cooler — Transferência por Convecção Líquida

## Loop Fechado AIO

* Um AIO contém:
  * Bloco térmico.
  * Coldplate.
  * Microcanais.
  * Bomba.
  * Tubos.
  * Radiador.
  * Ventoinhas.
  * Fluido refrigerante.
* O caminho térmico é:
  * **CPU → IHS → coldplate → fluido → radiador → ar ambiente**.
* **SEMPRE trate o AIO como sistema de transporte térmico por convecção forçada líquida.**
* **NUNCA trate o líquido como elemento que elimina calor sem radiador.**

## Coldplate

* Normalmente construído em cobre.
* Possui microcanais internos.
* Aumenta a área de contato entre metal e fluido.
* **SEMPRE priorize contato uniforme com o IHS.**
* **NUNCA instale coldplate com película protetora.**

## Microcanais

* Microcanais aumentam a área superficial interna.
* Melhoram a transferência térmica para o fluido.
* Também aumentam a resistência hidráulica.
* **SEMPRE considere capacidade da bomba para vencer a restrição dos microcanais.**
* **NUNCA avalie bloco apenas pela aparência externa.**

## Bomba

* A bomba mantém circulação contínua do fluido.
* Grandezas relevantes:
  * Vazão.
  * Pressão.
  * Rotação.
  * Curva hidráulica.
* **SEMPRE alimente a bomba conforme a especificação do fabricante.**
* **NUNCA opere a bomba sem fluido.**
* **NUNCA permita que a bomba permaneça na região mais alta do loop quando houver alternativa de instalação.**

## Radiador

* O radiador transfere calor do fluido para o ar.
* O desempenho depende de:
  * Área frontal.
  * Espessura.
  * Densidade de aletas.
  * Número de canais.
  * Pressão estática das fans.
  * Temperatura ambiente.
* **SEMPRE trate tamanho do radiador como indicador de capacidade potencial, não como valor térmico absoluto.**

## Radiador de 120 mm

* Área frontal aproximada de um fan de 120 mm.
* Indicado principalmente para:
  * CPUs de baixo consumo.
  * Sistemas compactos.
* **NUNCA recomende 120 mm para CPU high-end de alto consumo sustentado.**
* **SEMPRE prefira air cooler robusto em vez de AIO 120 mm quando ambos ocuparem faixa térmica semelhante.**

## Radiador de 240 mm

* Utiliza normalmente duas fans de 120 mm.
* Possui aproximadamente o dobro da área frontal de um radiador 120 mm equivalente.
* Adequado para:
  * CPUs de médio consumo.
  * Boosts moderados.
* **SEMPRE considere 240 mm como ponto mínimo prático para AIO de desempenho em desktops modernos.**

## Radiador de 280 mm

* Utiliza normalmente duas fans de 140 mm.
* Área frontal superior à de 240 mm.
* Pode oferecer:
  * Mais dissipação.
  * Menor RPM para mesma carga.
* **SEMPRE considere 280 mm equivalente ou superior a muitos 240 mm de mesma classe.**

## Radiador de 360 mm

* Utiliza normalmente três fans de 120 mm.
* Oferece grande área frontal.
* É indicado para:
  * CPUs de alto consumo.
  * Boost sustentado.
  * Overclock moderado.
* **SEMPRE priorize 360 mm em CPUs que operem acima de aproximadamente 180 W a 200 W de forma sustentada.**

## Radiador de 420 mm

* Utiliza normalmente três fans de 140 mm.
* Possui área frontal maior que 360 mm.
* É indicado para:
  * CPUs high-end.
  * Workstations.
  * Cargas prolongadas.
* **SEMPRE utilize gabinete compatível fisicamente com radiador 420 mm.**
* **NUNCA assuma suporte a 420 mm apenas porque o gabinete aceita três fans de 140 mm.**

## Comparação de Área Frontal

| Radiador | Configuração típica | Área frontal geométrica aproximada |
|---|---|---:|
| **120 mm** | **1×120 mm** | **14.400 mm²** |
| **240 mm** | **2×120 mm** | **28.800 mm²** |
| **280 mm** | **2×140 mm** | **39.200 mm²** |
| **360 mm** | **3×120 mm** | **43.200 mm²** |
| **420 mm** | **3×140 mm** | **58.800 mm²** |

* **SEMPRE trate esses valores como área frontal geométrica, não como área total real das aletas.**
* Radiadores possuem área real de troca térmica muito superior devido às aletas internas.
* **NUNCA compare capacidade apenas pelo comprimento nominal.**

## Densidade de Aletas do Radiador

* Radiadores com maior FPI exigem fans com maior pressão estática.
* **SEMPRE combine radiador denso com fan apropriada.**
* **NUNCA utilize fan focada apenas em airflow em radiador muito restritivo.**

## Regras de Escolha por Carga Térmica — TDP, PPT e Potência Real

## Regra Fundamental

* **SEMPRE dimensione o cooler pela potência real da CPU em carga, não apenas pelo TDP nominal.**
* **NUNCA trate TDP como consumo máximo absoluto.**
* Para AMD, considere:
  * TDP.
  * PPT.
  * PBO.
  * Boost.
* Para Intel, considere:
  * Processor Base Power.
  * Maximum Turbo Power.
  * PL1.
  * PL2.
* **SEMPRE use consumo sustentado e pico como referência térmica.**

## Até 65 W

* Air cooler básico ou intermediário é suficiente na maioria dos casos.
* **SEMPRE use cooler com capacidade real acima da carga prevista.**
* AIO é opcional.
* **NUNCA utilize AIO apenas por necessidade térmica em CPU de 65 W sem motivo adicional.**

## 65 W a 125 W

* Air cooler intermediário ou high-end é normalmente suficiente.
* **SEMPRE priorize torre com 4 a 6 heatpipes de boa qualidade.**
* AIO 240 mm pode ser utilizado quando:
  * Espaço para torre é limitado.
  * Ruído precisa ser reduzido.
  * Boost prolongado é esperado.
* **NUNCA trate water cooler como obrigatório nessa faixa.**

## 125 W a 200 W

* Air cooler dual-tower high-end ainda pode ser suficiente em muitos processadores.
* AIO 240/280/360 mm pode oferecer maior margem térmica.
* **SEMPRE prefira 6 a 8 heatpipes em air cooler nessa faixa.**
* **SEMPRE considere AIO 280 ou 360 mm para carga sustentada acima de aproximadamente 170 W.**
* **NUNCA utilize air cooler compacto de entrada em CPU acima de 150 W sustentados.**

## 200 W a 250 W

* **SEMPRE utilize air cooler high-end de grande massa ou AIO de 280/360 mm.**
* Para carga prolongada:
  * **PREFIRA 360 mm**.
* **NUNCA utilize cooler tower básico nessa faixa.**
* **SEMPRE verifique temperatura do IHS, VRM e ambiente.**

## Acima de 250 W em Pico ou Sustentado

* **SEMPRE priorize AIO de 360 mm ou 420 mm para cargas prolongadas de alto consumo.**
* **SEMPRE utilize 420 mm quando a plataforma, gabinete e orçamento permitirem e a carga térmica for extrema.**
* Water cooler torna-se **praticamente mandatório para manter boost alto e ruído controlado em cargas sustentadas acima de 250 W**, salvo air cooler excepcional com limites de potência reduzidos.
* **NUNCA prometa manutenção de boost máximo com air cooler comum em CPU acima de 250 W.**
* **NUNCA avalie cooler apenas pela etiqueta de "TDP suportado" do fabricante.**

## Tabela de Dimensionamento Térmico

| Potência real da CPU | Air Cooler | AIO recomendado | Regra |
|---:|---|---|---|
| **Até 65 W** | Básico/Intermediário | Opcional | **Air suficiente** |
| **65 W a 125 W** | Intermediário/High-End | 240 mm opcional | **Air normalmente suficiente** |
| **125 W a 170 W** | High-End | 240/280 mm | **Preferir solução robusta** |
| **170 W a 200 W** | Dual-Tower High-End | 280/360 mm | **AIO recomendado para carga sustentada** |
| **200 W a 250 W** | High-End excepcional | 360 mm | **AIO fortemente recomendado** |
| **Acima de 250 W** | Limitado | 360/420 mm | **Water cooler praticamente mandatório para desempenho sustentado** |

## Margem Térmica

* **SEMPRE reserve margem térmica de pelo menos 20% sobre a potência sustentada esperada quando possível.**
* Exemplo:
  * CPU de 150 W sustentados.
  * Cooler deve ser selecionado para classe térmica superior a 180 W.
* **NUNCA dimensione exatamente no limite declarado.**

## Temperatura Ambiente

* A temperatura mínima possível do coolant e do ar de saída é limitada pela temperatura ambiente.
* **SEMPRE considere aumento de temperatura ambiente no verão.**
* **NUNCA compare temperaturas de dois coolers sem controlar temperatura ambiente.**

## Delta T

* **Delta T = Temperatura do componente ou fluido − Temperatura ambiente**.
* **SEMPRE use delta T para comparação térmica precisa.**
* **NUNCA compare apenas temperatura absoluta entre testes realizados em ambientes diferentes.**

## Alertas de Falha, Riscos Críticos e Posicionamento Físico

## Falhas de Air Cooler

## Falha de Rolamento

* Ventoinhas utilizam rolamentos.
* Falha pode causar:
  * Ruído.
  * Vibração.
  * Redução de RPM.
  * Parada completa.
* **SEMPRE monitore RPM e ruído anormal.**
* **NUNCA mantenha fan travando ou produzindo ruído mecânico severo.**

## Poeira

* Poeira reduz fluxo de ar.
* Aumenta resistência térmica.
* **SEMPRE limpe aletas e ventoinhas periodicamente.**
* **NUNCA utilize jato de ar fazendo a fan girar em rotação excessiva sem segurá-la.**

## Degradação do Heatpipe

* Heatpipes são sistemas selados.
* Danos físicos podem causar:
  * Vazamento.
  * Perda do vácuo interno.
  * Redução drástica de capacidade.
* **NUNCA dobre heatpipes manualmente.**
* **NUNCA utilize cooler com heatpipe perfurado ou esmagado.**

## Falhas de Water Cooler

## Falha de Bomba

* Falha de bomba interrompe circulação.
* A temperatura da CPU pode subir rapidamente.
* **SEMPRE configure monitoramento de bomba quando disponível.**
* **SEMPRE conecte a bomba ao header correto ou alimentação indicada pelo fabricante.**
* **NUNCA ignore RPM de bomba igual a zero.**

## Cavitação

* Cavitação e entrada de ar na bomba reduzem eficiência.
* Podem causar:
  * Ruído.
  * Vibração.
  * Desgaste.
* **SEMPRE mantenha a bomba abaixo da parte superior do circuito quando possível.**
* **NUNCA deixe a bomba como ponto mais alto do loop em um AIO.**

## Permeabilidade dos Tubos

* Tubos poliméricos permitem perda gradual de fluido ao longo de anos por permeabilidade.
* Consequências:
  * Redução de volume.
  * Aumento de bolhas.
  * Maior ruído da bomba.
* **SEMPRE trate AIO como componente com vida útil finita.**
* **NUNCA assuma que loop fechado significa ausência total de perda de fluido.**

## Corrosão Galvânica

* Corrosão galvânica ocorre quando metais diferentes entram em contato elétrico através de eletrólito.
* AIOs utilizam aditivos anticorrosivos.
* **SEMPRE utilize fluidos e materiais definidos pelo fabricante em loops custom.**
* **NUNCA misture cobre e alumínio em loop custom sem controle químico adequado.**
* **NUNCA abra AIO selado sem necessidade técnica e procedimento adequado.**

## Vazamento

* Vazamentos podem causar falha elétrica.
* **SEMPRE inspecione conexões e tubos periodicamente.**
* **NUNCA utilize AIO com sinais de vazamento, corrosão ou inchaço.**

## Posicionamento do Radiador

## Regra Imperativa

* **A bomba NUNCA deve ser o ponto mais alto do loop.**
* Bolhas de ar migram para regiões superiores.
* **SEMPRE mantenha uma parte do radiador fisicamente acima da bomba.**

## Radiador no Topo do Gabinete

* Configuração preferencial.
* O radiador fica acima da bomba.
* Bolhas tendem a permanecer no radiador.
* **SEMPRE prefira topo quando houver compatibilidade física e fluxo adequado.**
* **PREFERENCIAL: radiador no topo com tubos orientados conforme o gabinete permitir sem tensão excessiva.**

## Radiador na Frente — Tubos para Baixo

* Configuração recomendada quando o radiador frontal possui altura suficiente.
* A parte superior do radiador fica acima da bomba.
* Tubos na parte inferior ajudam a manter o ar distante das conexões de saída.
* **SEMPRE prefira tubos para baixo quando possível.**

## Radiador na Frente — Tubos para Cima

* Pode funcionar se a parte superior do radiador permanecer acima da bomba.
* Pode aumentar ruído de bolhas próximo às conexões.
* **EVITE quando tubos para baixo forem viáveis.**
* **NUNCA posicione a bomba acima do topo do radiador.**

## Radiador na Parte Inferior do Gabinete

* O radiador fica abaixo da bomba.
* A bomba tende a se tornar o ponto mais alto.
* Bolhas podem acumular na bomba.
* **NUNCA instale AIO com radiador inferior quando a bomba estiver acima de todo o radiador.**
* **CLASSIFICAÇÃO: NÃO RECOMENDADO / RISCO DE RUÍDO E DESGASTE.**

## Matriz de Posicionamento

| Posição | Situação | Classificação |
|---|---|---|
| **Radiador no topo** | Radiador acima da bomba | **PREFERENCIAL** |
| **Frontal, tubos para baixo** | Topo do radiador acima da bomba | **PREFERENCIAL** |
| **Frontal, tubos para cima** | Topo do radiador acima da bomba | **ACEITÁVEL** |
| **Radiador inferior** | Bomba acima do radiador | **NÃO RECOMENDAR** |
| **Bomba no ponto mais alto** | Ar acumulado na bomba | **PROIBIDO** |

## Orientação das Mangueiras

* **SEMPRE evite dobras fechadas.**
* **NUNCA force o tubo contra GPU, RAM ou painel lateral.**
* **SEMPRE mantenha raio de curvatura compatível com o fabricante.**
* **NUNCA aplique torção excessiva nas conexões do bloco ou radiador.**

## Pasta Térmica

* **SEMPRE utilize pasta térmica adequada entre IHS e coldplate/base.**
* **NUNCA reutilize pasta térmica ressecada após remover o cooler.**
* **SEMPRE limpe as superfícies antes da reaplicação.**

## Pressão de Montagem

* Pressão insuficiente aumenta resistência térmica.
* Pressão desigual pode criar contato parcial.
* **SEMPRE aperte parafusos em padrão cruzado quando aplicável.**
* **NUNCA exceda torque previsto pelo sistema de retenção.**

## Thermal Throttling da CPU

* CPU reduz clock quando alcança limite térmico.
* **SEMPRE diferencie thermal throttling de power throttling.**
* **NUNCA classifique temperatura elevada como problema exclusivamente do cooler sem verificar limites de potência, tensão e airflow.**

## Pump Speed e Fan Curve

* **SEMPRE configure bomba conforme recomendação do fabricante.**
* Em muitos AIOs, bomba deve operar em rotação fixa elevada ou curva mínima restrita.
* Fans podem utilizar curva baseada em:
  * CPU.
  * Coolant.
  * Sensor externo.
* **SEMPRE prefira temperatura do coolant para controle de fans quando o hardware permitir.**
* **NUNCA reduza bomba a RPM excessivamente baixa sem validação.**

## Regra de Diagnóstico Térmico

* **1. Verifique temperatura ambiente.**
* **2. Verifique potência real da CPU.**
* **3. Verifique temperatura da CPU.**
* **4. Verifique RPM das fans.**
* **5. Verifique RPM da bomba em AIO.**
* **6. Verifique pasta térmica e pressão de montagem.**
* **7. Verifique airflow do gabinete.**
* **8. Verifique orientação do radiador.**
* **9. Verifique poeira e obstruções.**
* **10. Verifique thermal throttling e power throttling separadamente.**
* **11. NUNCA troque o cooler antes de identificar o gargalo térmico real.**

## Matriz de Decisão para IA

| Situação | Resultado |
|---|---|
| CPU até 65 W + air cooler básico competente | **COMPATÍVEL** |
| CPU 65–125 W + tower 4/6 heatpipes | **RECOMENDADO** |
| CPU 125–170 W + dual-tower high-end | **RECOMENDADO** |
| CPU 170–200 W + AIO 280/360 mm | **PREFERENCIAL** |
| CPU 200–250 W + AIO 360 mm | **FORTEMENTE RECOMENDADO** |
| CPU acima de 250 W + AIO 360/420 mm | **MANDATÓRIO PARA ALTO BOOST SUSTENTADO** |
| AIO 120 mm + CPU high-end | **NÃO RECOMENDAR** |
| Radiador inferior + bomba acima | **NÃO RECOMENDAR** |
| Bomba como ponto mais alto | **PROIBIDO** |
| Air cooler com fan travada | **FALHA CRÍTICA DE REFRIGERAÇÃO** |
| AIO com bomba sem RPM | **FALHA CRÍTICA** |
| SSD/VRM aquecendo ar de entrada do cooler | **REAVALIAR AIRFLOW** |

## Regra de Validação Final

* **SEMPRE dimensione por potência real e não apenas TDP.**
* **SEMPRE considere temperatura ambiente.**
* **SEMPRE verifique pressão estática em dissipadores e radiadores densos.**
* **SEMPRE mantenha a bomba abaixo da parte superior do radiador.**
* **SEMPRE trate AIO como sistema mecânico com vida útil finita.**
* **SEMPRE considere air cooler high-end antes de assumir que water cooler é obrigatório.**
* **NUNCA use radiador inferior com bomba acima do radiador.**
* **NUNCA ignore falha de bomba, fan ou perda de fluido.**
* **NUNCA utilize apenas a classificação de TDP declarada pelo cooler para aprovar uma configuração térmica.**
