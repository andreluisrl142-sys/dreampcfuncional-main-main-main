# Diagnóstico de VRM: Temperatura, Throttling e Estabilidade

## Regra Fundamental

* **NUNCA diagnostique VRM apenas observando a temperatura da CPU.**
* **SEMPRE monitore clocks, potência, estabilidade e sensores disponíveis.**
* **SEMPRE diferencie thermal throttling da CPU de limitação térmica ou energética da placa-mãe.**

# Sintomas Possíveis de VRM Inadequado

* Queda de clock sob carga prolongada.
* Performance reduzida depois de alguns minutos.
* Reinicializações.
* Desligamentos.
* Instabilidade all-core.
* Power throttling.
* Oscilação de clocks.
* Região do VRM excessivamente quente.

# CPU Fria + Clock Baixo

* Se a CPU está abaixo do limite térmico e o clock cai:
  * Verificar power limit.
  * Verificar corrente.
  * Verificar VRM.
  * Verificar BIOS.
* **NUNCA culpe o cooler da CPU imediatamente.**

# CPU Quente + Clock Baixo

* Pode indicar:
  * Thermal throttling da CPU.
  * Cooler inadequado.
  * Montagem incorreta.
  * Pasta térmica.
* Pode coexistir com VRM quente.

# Power Throttling

* A CPU pode reduzir frequência porque:
  * PL1/PL2 foi atingido.
  * PPT/TDC/EDC foi atingido.
  * A placa impôs proteção.
  * O VRM atingiu condição limitante.
* **NUNCA classifique todo power throttling como defeito.**
* Um limite pode ser intencional para proteger a plataforma.

# Temperatura do VRM

* O limite máximo varia conforme MOSFET/power stage.
* **NUNCA invente um limite universal para todo VRM.**
* Prefira:
  * Especificação do componente.
  * Sensor oficial.
  * Testes independentes.

# Faixa Conservadora de Alerta

* Estas faixas servem apenas para triagem:
  * **Abaixo de 70°C:** normalmente confortável, se a leitura for confiável.
  * **70–85°C:** observar carga e airflow.
  * **85–100°C:** atenção elevada; validar projeto, sensor e comportamento.
  * **Acima de 100°C:** investigar imediatamente.
* **NUNCA trate essas faixas como limite absoluto de todos os MOSFETs.**

# Sensor Ausente

* Se não houver sensor:
  * **NUNCA invente temperatura.**
  * Procure testes independentes.
  * Observe clocks e comportamento sob carga.

# Gaming

* Teste um jogo CPU-heavy.
* Observe:
  * CPU Package Power.
  * Effective Clock.
  * Temperatura da CPU.
  * Estabilidade.
  * Flags de limitação.

# Carga All-Core

* Exemplos:
  * Render.
  * Encode.
  * Cinebench.
  * Blender.
  * Compilação.
* **NUNCA use stress extremo como único retrato do uso normal.**
* Para workstation, teste prolongado é relevante.

# Duração do Teste

* VRM pode parecer estável nos primeiros minutos.
* A temperatura pode continuar subindo.
* **SEMPRE considere equilíbrio térmico em cargas longas.**

# Telemetria

* Quando disponíveis, observar:
  * VRM/MOS temperature.
  * CPU Package Power.
  * Effective Clock.
  * Thermal Limit flags.
  * Power Limit flags.
* **NUNCA dependa de um único sensor incorretamente rotulado.**

# Thermal Throttling da CPU

* CPU reduz clock para proteger-se ao atingir sua condição térmica limite.
* Geralmente acompanha alta temperatura do próprio processador.

# Limitação Relacionada ao VRM

* Pode aparecer como:
  * Queda de clock após aquecimento prolongado.
  * CPU abaixo do limite térmico.
  * Performance recuperada com melhor airflow.
  * Performance recuperada com power limit menor.

# Instabilidade

## Possíveis Causas

* VRM.
* RAM.
* PSU.
* CPU.
* BIOS.
* Overclock.
* Undervolt instável.
* Driver/software.

* **NUNCA atribua crash automaticamente ao VRM.**

# Procedimento de Diagnóstico

* **1. Restaurar BIOS para configuração estável.**
* **2. Confirmar BIOS compatível.**
* **3. Monitorar CPU Package Power.**
* **4. Monitorar clocks efetivos.**
* **5. Monitorar temperaturas disponíveis.**
* **6. Verificar flags de limitação.**
* **7. Testar gaming.**
* **8. Testar carga all-core moderada.**
* **9. Melhorar airflow e repetir.**
* **10. Aplicar power limit conservador e comparar.**

# Teste com Fan Direcionada ao VRM

* Se o desempenho melhora claramente ao adicionar fluxo direto:
  * Há forte indício de limitação térmica na região da placa.
* **NUNCA use esse resultado isoladamente para declarar defeito.**

# Teste com Power Limit Menor

* Se clocks estabilizam:
  * A carga elétrica/térmica provavelmente participa do problema.

# Sem Mudança com Airflow

* Investigar:
  * CPU.
  * PSU.
  * BIOS.
  * RAM.
  * software.
  * limite configurado.

# Classificação

## NORMAL

* Clock estável.
* Sem flags inesperadas.
* Temperaturas coerentes.

## ATENÇÃO

* Temperatura elevada ou queda pequena de clock.

## LIMITAÇÃO PROVÁVEL

* Queda recorrente sob carga após aquecimento.

## VALIDAÇÃO NECESSÁRIA

* Sensores ou dados insuficientes.

# Formato Obrigatório

**Diagnóstico do VRM: LIMITAÇÃO PROVÁVEL — a CPU permanece abaixo do limite térmico, mas perde clock após carga prolongada e recupera desempenho com airflow adicional sobre o VRM.**

# Regra Final

* **NUNCA diagnostique tocando componentes energizados.**
* **NUNCA use apenas temperatura da CPU.**
* **SEMPRE correlacione temperatura, potência, clock e tempo de carga.**
