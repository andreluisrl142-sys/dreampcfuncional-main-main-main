# Compatibilidade de Soquetes e Memória RAM

| Soquete | Plataforma | Processadores Compatíveis | Tipo de RAM | Canais de Memória | Slots DIMM Típicos | Capacidade Máxima Típica |
|---|---|---|---|---:|---:|---:|
| AM4 | AMD | Ryzen 1000, 2000, 3000, 4000G, 5000 e APUs compatíveis com BIOS da placa-mãe | DDR4 UDIMM | 2 | 2–4 | 64–128 GB |
| AM5 | AMD | Ryzen 7000, 8000G, 9000 e gerações AM5 compatíveis | DDR5 UDIMM | 2 | 2–4 | 96–256 GB |
| LGA1700 | Intel | Core 12ª, 13ª e 14ª geração; Pentium Gold e Celeron compatíveis | DDR4 UDIMM ou DDR5 UDIMM, conforme a placa-mãe | 2 | 2–4 | 64–256 GB |

| Padrão de Memória | Formato | Contatos | Uso | Capacidade Comum por Módulo | Limite Físico Típico em Desktop |
|---|---|---:|---|---:|---:|
| DDR4 | UDIMM | 288 pinos | Desktop | 4–32 GB | 128 GB em 4 slots |
| DDR5 | UDIMM | 288 pinos | Desktop | 8–64 GB | 256 GB em 4 slots |

| Regra de Compatibilidade | AM4 | AM5 | LGA1700 |
|---|---|---|---|
| CPU AM4 em placa AM4 | Compatível com chipset/BIOS adequados | Incompatível | Incompatível |
| CPU AM5 em placa AM5 | Incompatível | Compatível com chipset/BIOS adequados | Incompatível |
| CPU LGA1700 em placa LGA1700 | Incompatível | Incompatível | Compatível com chipset/BIOS adequados |
| DDR4 em placa DDR4 | Compatível | Incompatível | Compatível somente em placas LGA1700 DDR4 |
| DDR5 em placa DDR5 | Incompatível | Compatível | Compatível somente em placas LGA1700 DDR5 |
| DDR4 em slot DDR5 | Incompatível | Incompatível | Incompatível |
| DDR5 em slot DDR4 | Incompatível | Incompatível | Incompatível |

## Ryzen 5000 em B450 e B550 — Verificação de BIOS

* **SEMPRE prefira uma B550 de construção adequada para uma nova build com Ryzen 5000 quando ela couber no orçamento.**
* **NUNCA considere apenas o soquete AM4 suficiente para garantir que uma placa-mãe reconheça um Ryzen 5000.**
* As placas B450 foram lançadas antes da família Ryzen 5000 e uma unidade com BIOS antiga pode não iniciar com esse processador.
* Uma placa B450 nova pode chegar atualizada de fábrica, mas isso **NUNCA deve ser presumido**.
* **SEMPRE consulte a lista oficial de CPUs do modelo e da revisão exatos da placa-mãe e confirme a versão mínima de BIOS exigida.**
* Se a versão instalada for anterior à mínima, **atualize a BIOS antes de instalar o Ryzen 5000**.
* Se a placa não tiver BIOS Flashback, a atualização pode exigir um processador já reconhecido ou o serviço da loja/assistência técnica.
* B550 é normalmente a escolha mais coerente para Ryzen 5 e Ryzen 7 5000, mas o chipset sozinho não garante VRM, conectividade ou BIOS adequados; **SEMPRE valide o modelo exato**.
