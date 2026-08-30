# BIOS e UEFI: Compatibilidade de CPU, Atualização e Regras de Segurança

## Regra Fundamental

* **SOQUETE IGUAL NÃO GARANTE BOOT.**
* **SEMPRE valide a versão de BIOS/UEFI necessária para o processador exato.**
* **SEMPRE consulte a CPU Support List do fabricante da placa-mãe.**
* **NUNCA aprove uma CPU apenas porque pertence ao mesmo soquete da placa.**
* **NUNCA atualize BIOS sem identificar modelo e revisão exatos da placa-mãe.**

# BIOS e UEFI

## BIOS

* Firmware responsável pela inicialização básica do computador.
* Executa:
  * POST.
  * Inicialização de dispositivos.
  * Configuração de hardware.
  * Entrega do processo de boot ao sistema operacional.

## UEFI

* Implementação moderna de firmware.
* Pode oferecer:
  * Interface gráfica.
  * Boot GPT.
  * Secure Boot.
  * Atualização por interface integrada.
  * Suporte moderno a NVMe e dispositivos.
* **NUNCA trate BIOS e UEFI como sinônimos técnicos perfeitos, embora "BIOS" seja frequentemente usado de forma genérica.**

# CPU Support List

* **SEMPRE priorize a lista oficial de CPUs suportadas do fabricante da placa-mãe.**
* A lista pode indicar:
  * Modelo da CPU.
  * Versão mínima da BIOS.
  * Data de suporte.
* **SEMPRE compare o modelo exato da CPU.**
* **NUNCA use apenas a geração do processador.**

# Versão Mínima

* Uma placa pode utilizar o soquete correto e ainda não reconhecer CPUs lançadas posteriormente.
* Exemplo conceitual:
  * Placa fabricada antes da CPU.
  * BIOS antiga.
  * CPU fisicamente encaixa.
  * Sistema não realiza POST.
* **SEMPRE trate CPU posterior à placa como possível necessidade de atualização até confirmação oficial.**

# AMD AM4

* A plataforma AM4 abrange várias gerações de Ryzen.
* Placas antigas podem precisar de BIOS atualizada para Ryzen posteriores.
* **SEMPRE validar chipset + modelo da placa + CPU Support List + BIOS.**
* **NUNCA assumir que toda B450 suporta qualquer Ryzen 5000 sem atualização.**
* **NUNCA assumir que toda X370/B350 suporta toda CPU AM4.**

# AMD AM5

* Ryzen 7000, 8000G e 9000 utilizam AM5 nos modelos correspondentes.
* Placas série 600 podem exigir BIOS atualizada para CPUs lançadas posteriormente.
* **SEMPRE verificar versão mínima para Ryzen 8000 e 9000.**
* **SEMPRE considerar atualizações de AGESA indicadas pelo fabricante.**

# Intel LGA1700

* Abrange Intel Core desktop de 12ª, 13ª e 14ª gerações.
* Placas série 600 podem exigir BIOS para 13ª/14ª geração.
* Placas série 700 também podem exigir atualização para determinados modelos posteriores.
* **SEMPRE verificar suporte específico da CPU.**
* **NUNCA concluir suporte de 14ª geração apenas por ser LGA1700.**

# Intel LGA1200

* Abrange principalmente 10ª e 11ª gerações.
* Existem restrições por chipset.
* **SEMPRE verificar lista oficial.**
* **NUNCA usar somente o soquete como critério.**

# Revisão da Placa-Mãe

* Um mesmo nome comercial pode possuir revisões diferentes.
* Exemplo:
  * Rev. 1.0.
  * Rev. 1.1.
  * Rev. 2.0.
* Essas revisões podem possuir:
  * BIOS diferente.
  * PCB diferente.
  * Controladores diferentes.
* **SEMPRE confirme a revisão impressa na placa quando o fabricante separar downloads por revisão.**
* **NUNCA grave BIOS de revisão diferente.**

# BIOS Flashback

## Conceito

* Algumas placas permitem atualizar firmware sem CPU compatível instalada.
* Pode receber nomes diferentes conforme fabricante.

## Regras

* **SEMPRE siga o procedimento oficial do fabricante.**
* **SEMPRE utilize a porta USB específica quando exigida.**
* **SEMPRE renomeie o arquivo somente quando o fabricante exigir.**
* **NUNCA interrompa alimentação durante o processo.**
* **NUNCA pressione repetidamente o botão durante atualização.**

# Atualização com CPU Instalada

* Se a placa já realiza POST:
  * Preferir utilitário integrado à UEFI quando recomendado pelo fabricante.
* **NUNCA atualizar BIOS durante instabilidade elétrica ou overclock instável.**
* **SEMPRE restaurar configurações estáveis antes de atualizar.**

# Atualização pelo Sistema Operacional

* Alguns fabricantes oferecem ferramentas no Windows.
* **PREFIRA método integrado à UEFI ou mecanismo oficial de flash quando disponível.**
* **NUNCA use utilitário de terceiros não autorizado para gravar firmware.**

# Energia Durante Atualização

* Interrupção pode corromper firmware.
* **SEMPRE garanta alimentação estável.**
* Em ambientes críticos:
  * UPS/nobreak adequado pode reduzir risco.
* **NUNCA desligue o sistema durante escrita da BIOS.**

# Arquivo de BIOS

* **SEMPRE baixe firmware para o modelo exato da placa.**
* **SEMPRE confirme revisão quando aplicável.**
* **NUNCA utilize BIOS de placa visualmente semelhante.**
* **NUNCA altere o arquivo manualmente sem procedimento oficial.**

# BIOS Beta

* Pode introduzir:
  * Suporte a CPUs novas.
  * Correções.
  * Mudanças de AGESA/microcode.
* Também pode possuir riscos de regressão.
* **SEMPRE diferencie BIOS estável de beta.**
* **NUNCA recomende beta automaticamente se uma versão estável compatível existir.**

# Downgrade de BIOS

* Nem toda placa permite downgrade.
* Algumas versões alteram:
  * Boot block.
  * AGESA.
  * Microcode.
* **NUNCA assumir que downgrade é permitido.**
* **SEMPRE consultar procedimento oficial.**

# AGESA

* Utilizado em plataformas AMD para inicialização e suporte de plataforma.
* Atualizações podem alterar:
  * Compatibilidade de CPU.
  * Training de memória.
  * Estabilidade.
* **SEMPRE considerar AGESA quando citado pelo fabricante.**
* **NUNCA utilizar número de AGESA isoladamente sem a BIOS correspondente da placa.**

# Intel Microcode e Firmware

* Atualizações de BIOS podem conter:
  * Microcode.
  * Firmware de controladores.
  * Correções de compatibilidade.
* **SEMPRE seguir versões publicadas pelo fabricante da placa.**

# CMOS

## Clear CMOS

* Restaura configurações da UEFI para padrão.
* Pode ser útil após:
  * Overclock instável.
  * Falha de memória.
  * Configuração incorreta.
* **NUNCA confunda Clear CMOS com atualização de BIOS.**
* **NUNCA execute procedimento com energia conectada quando o manual exigir desligamento total.**

# Memory Training

* DDR5 pode realizar training prolongado após:
  * Atualização de BIOS.
  * Troca de memória.
  * Clear CMOS.
* **NUNCA desligue imediatamente o sistema apenas porque o primeiro POST demorou mais que o normal.**
* **SEMPRE aguarde o tempo apropriado indicado pelo fabricante.**

# Secure Boot

* Recurso de segurança do UEFI.
* Pode exigir:
  * UEFI mode.
  * Chaves válidas.
  * Configuração de CSM.
* **NUNCA desative Secure Boot apenas para resolver incompatibilidade de CPU.**
* Compatibilidade de CPU é questão separada.

# CSM

* Compatibility Support Module.
* Pode permitir compatibilidade com métodos legados.
* **NUNCA trate CSM como requisito normal para hardware moderno.**
* Pode interferir com:
  * Secure Boot.
  * Boot UEFI puro.
  * Algumas configurações de GPU/OS.

# Resizable BAR / Above 4G Decoding

* Podem exigir BIOS compatível.
* **SEMPRE valide suporte de CPU, chipset, BIOS e GPU.**
* **NUNCA classifique ausência de ReBAR como incompatibilidade física da GPU.**

# Boot NVMe

* Placas modernas normalmente possuem suporte quando previsto pelo fabricante.
* Placas antigas podem detectar NVMe sem permitir boot.
* **SEMPRE validar suporte de boot em plataformas antigas.**

# Recuperação de BIOS

* Algumas placas possuem:
  * Dual BIOS.
  * BIOS Flashback.
  * Recovery mode.
* **SEMPRE seguir método oficial.**
* **NUNCA assumir que toda placa possui recuperação automática.**

# Ordem de Verificação para CPU Nova

* **1. Identifique CPU exata.**
* **2. Identifique placa-mãe exata.**
* **3. Identifique revisão da placa.**
* **4. Consulte CPU Support List.**
* **5. Identifique BIOS mínima.**
* **6. Compare com BIOS instalada.**
* **7. Verifique necessidade de CPU antiga para atualizar.**
* **8. Verifique existência de Flashback.**
* **9. Atualize somente se necessário.**
* **10. Após atualização, restaure configurações e valide estabilidade.**

# Estados de Compatibilidade

## COMPATÍVEL

* CPU consta na lista oficial.
* BIOS instalada atende ou supera a versão mínima exigida.

## COMPATÍVEL APÓS ATUALIZAÇÃO

* CPU consta na lista.
* BIOS atual é anterior à versão mínima.
* Método seguro de atualização existe.

## VALIDAÇÃO NECESSÁRIA

* Versão atual da BIOS desconhecida.
* Revisão da placa desconhecida.
* CPU Support List não confirmada.

## NÃO RECOMENDADO

* Apenas BIOS beta oferece suporte e existe risco relevante sem necessidade.
* Procedimento exige hardware adicional indisponível.

## INCOMPATÍVEL

* CPU não consta como suportada.
* Chipset/plataforma não suporta a geração.
* Soquete é diferente.

# Matriz de Diagnóstico

| Situação | Resultado |
|---|---|
| Socket igual + CPU na lista + BIOS adequada | **COMPATÍVEL** |
| Socket igual + CPU na lista + BIOS antiga | **COMPATÍVEL APÓS ATUALIZAÇÃO** |
| Socket igual + BIOS desconhecida | **VALIDAÇÃO NECESSÁRIA** |
| Socket igual + CPU ausente da lista | **NÃO RECOMENDAR / INCOMPATÍVEL FUNCIONALMENTE** |
| BIOS de outra revisão | **PROIBIDO** |
| Atualização interrompida | **RISCO DE CORRUPÇÃO DE FIRMWARE** |

# Formato Obrigatório de Resposta

**BIOS/CPU: COMPATÍVEL — CPU consta na lista oficial e a BIOS instalada atende à versão mínima.**

ou

**BIOS/CPU: VALIDAÇÃO NECESSÁRIA — soquete e chipset são coerentes, mas a versão instalada da BIOS ainda não foi confirmada.**

ou

**BIOS/CPU: COMPATÍVEL APÓS ATUALIZAÇÃO — a CPU é suportada a partir da BIOS X. Atualizar pelo procedimento oficial antes da instalação.**

# Regra Final

* **NUNCA aprove CPU apenas pelo socket.**
* **SEMPRE confirme CPU Support List.**
* **SEMPRE confirme BIOS mínima.**
* **SEMPRE confirme revisão da placa quando aplicável.**
* **NUNCA use firmware de modelo ou revisão diferente.**
* **NUNCA interrompa uma atualização em andamento.**
