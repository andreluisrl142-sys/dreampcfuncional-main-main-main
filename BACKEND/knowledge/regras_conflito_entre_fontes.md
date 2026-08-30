# Regras de Conflito entre Fontes de Dados do DreamPC

## Regra Fundamental

* **NUNCA misture informações conflitantes silenciosamente.**
* **SEMPRE identifique qual fonte possui prioridade para cada tipo de dado.**
* **SEMPRE diferencie preço, especificação técnica, compatibilidade e recomendação.**
* **NUNCA permita que memória interna da LLM sobrescreva dado explicitamente cadastrado na base.**

# Hierarquia Geral de Fontes

## Preço

1. **Preço explicitamente fornecido pelo responsável pela base.**
2. Catálogo de preços vigente.
3. Dados externos somente quando autorizados.
4. **NUNCA usar memória do modelo como preço atual.**

## Compatibilidade Técnica

1. Modelo exato do componente.
2. Documentação oficial do fabricante.
3. Regras técnicas da base RAG.
4. Testes independentes confiáveis quando necessários.
5. **NUNCA usar descrição genérica de marketplace como autoridade final.**

## BIOS

1. CPU Support List oficial.
2. Página oficial de BIOS.
3. Manual oficial.
4. **NUNCA inferir suporte apenas pelo socket.**

# Preço Cadastrado vs Preço Encontrado

* Se a base possui preço:
  * **SEMPRE use o preço da base.**
* Se outro sistema retornar preço diferente:
  * **NUNCA substituir automaticamente.**
* Registrar:
  * Preço da base.
  * Data/origem se disponível.
* **Somente atualização explícita deve substituir preço vigente.**

# Produto com Nome Ambíguo

* Exemplos:
  * RTX 5060 Ti sem VRAM.
  * Fonte MSI 650 W sem modelo.
  * RAM 16 GB sem quantidade de módulos.
* **NUNCA associar automaticamente preço ou especificação de uma variante.**
* Estado:
  * **VALIDAÇÃO NECESSÁRIA.**

# Variante de VRAM

* Se a base possui:
  * RTX 5060 Ti 8 GB.
  * RTX 5060 Ti 16 GB.
* E a consulta contém:
  * RTX 5060 Ti.
* **NUNCA escolher uma das duas por aproximação.**
* **SEMPRE pedir ou buscar a variante exata.**

# CPU com Nome Divergente

* Se existir divergência como:
  * Ryzen 5 5700.
  * Ryzen 7 5700.
* **NUNCA corrigir silenciosamente.**
* Se o responsável pela base corrigir explicitamente:
  * Atualizar o registro.
  * Utilizar a versão mais recente.
* **SEMPRE preservar histórico apenas quando necessário, mas não misturar valores ativos.**

# Mesma Peça com Dois Preços

* Se houver duas entradas do mesmo modelo:
  * Identificar qual foi fornecida mais recentemente.
* **Preço mais recente explicitamente fornecido = vigente.**
* **NUNCA calcular média entre preços conflitantes.**
* **NUNCA escolher o menor automaticamente.**

# Preço em Moedas Diferentes

* BRL e USD não são diretamente comparáveis.
* **NUNCA converter automaticamente sem regra/autorização.**
* **NUNCA misturar tabela BRL com orçamento USD.**
* Estado:
  * **MOEDA INCOMPATÍVEL / VALIDAÇÃO NECESSÁRIA.**

# Especificação Oficial vs Marketplace

* Se marketplace informa dado diferente do fabricante:
  * **PREFIRA fabricante para especificação técnica.**
* Marketplace pode ser usado para:
  * Preço.
  * Disponibilidade.
* **NUNCA use marketplace como autoridade superior para socket, TDP, dimensões ou conectores.**

# Manual vs Página Comercial

* Para:
  * Slots.
  * Lanes.
  * Compartilhamento.
  * Headers.
  * BIOS.
* **PREFIRA manual e documentação técnica.**

# Arquivo RAG vs Conhecimento da LLM

* Quando a base define uma regra:
  * **A LLM deve seguir a base.**
* Se a LLM "lembrar" algo diferente:
  * **NUNCA sobrescrever silenciosamente.**
* Se houver forte indício de erro na base:
  * Marcar conflito.
  * Solicitar validação ou atualização.
* **NUNCA inventar correção.**

# Conflito entre Arquivos MD

## Regra de Especificidade

* Arquivo especializado tem prioridade sobre regra genérica.
* Exemplo:
  * `compatibilidade_gpu_fonte_conectores.md`
  * tem prioridade para conectores de GPU sobre regra genérica da matriz global.

## Regra de Orquestração

* `matriz_compatibilidade_global.md` define:
  * Ordem.
  * Estados.
  * Bloqueios.
* Arquivos especializados definem:
  * Critérios técnicos específicos.

## Regra

* **NUNCA permitir que a matriz global contradiga regra técnica especializada.**
* Se houver conflito:
  * Arquivo especializado vence no conteúdo técnico.
  * Matriz global vence na forma de classificação.

# Conflito de Compatibilidade

## Exemplo

* Arquivo genérico:
  * "AM4 + B550 = compatível."
* Arquivo BIOS:
  * "BIOS mínima não confirmada."
* Resultado:
  * **VALIDAÇÃO NECESSÁRIA**, não COMPATÍVEL.

## Regra

* **A condição mais restritiva vence.**

# Conflito de VRM

* Socket e BIOS podem estar corretos.
* VRM pode ser inadequado.
* Resultado:
  * **NÃO RECOMENDADO**, mesmo com boot possível.

# Conflito de Gabinete

* Placa-mãe pode ser compatível.
* GPU pode não caber.
* Resultado global:
  * **BUILD INCOMPATÍVEL.**
* **NUNCA usar compatibilidade parcial para aprovar a build inteira.**

# Conflito de Fonte

* Wattagem pode ser suficiente.
* Conectores podem ser insuficientes.
* Resultado:
  * **INCOMPATÍVEL.**

* Wattagem e conectores podem ser suficientes.
* Qualidade elétrica desconhecida.
* Resultado:
  * **VALIDAÇÃO NECESSÁRIA.**

# Conflito de RAM

* DDR correto.
* Frequência XMP acima do suporte validado.
* Resultado:
  * **COMPATÍVEL COM RESTRIÇÕES / VALIDAÇÃO NECESSÁRIA.**
* **NUNCA marcar como incompatível apenas por clock superior se puder operar em perfil inferior compatível.**

# Conflito de SSD

* SSD Gen4 em slot Gen3:
  * **COMPATÍVEL COM LIMITAÇÃO.**
* **NUNCA classificar como incompatível.**

# Conflito de Gargalo

* Gargalo não altera compatibilidade física.
* **NUNCA reclassifique socket, RAM ou PSU por causa de gargalo.**
* Desempenho deve permanecer categoria separada.

# Dados Ausentes

* Ausência de informação:
  * **NÃO é compatibilidade.**
  * **NÃO é incompatibilidade.**
* Estado correto:
  * **VALIDAÇÃO NECESSÁRIA.**

# Dados Contraditórios

* Quando duas fontes de mesma prioridade divergem:
  * Não escolher aleatoriamente.
  * Informar conflito.
  * Solicitar dado adicional.
* **NUNCA ocultar divergência.**

# Atualização de Base

* Novo dado explicitamente fornecido pelo responsável:
  * Pode substituir registro antigo inequívoco.
* **SEMPRE atualizar todas as regras dependentes quando a mudança for estrutural.**
* Exemplo:
  * CPU corrigida.
  * Preço corrigido.
  * Potência corrigida.

# Chave de Identificação de Produto

## CPU

* Fabricante.
* Família.
* Modelo.
* Sufixo.

## GPU

* Chip.
* VRAM.
* Fabricante da placa quando dimensões/conectores importarem.
* Modelo exato.

## RAM

* DDR.
* Capacidade total.
* Número de módulos.
* Capacidade por módulo.
* Velocidade.
* CL quando disponível.

## PSU

* Fabricante.
* Série.
* Modelo.
* Potência.
* Revisão quando aplicável.

## Placa-Mãe

* Fabricante.
* Modelo.
* Revisão.

## SSD

* Fabricante/modelo.
* Capacidade.
* SATA/NVMe.
* Geração PCIe.

# Regra de Correspondência

* **SEMPRE prefira correspondência exata.**
* **NUNCA use substring ambígua para associar produto.**
* Exemplo:
  * "RTX 5060 Ti" não deve casar automaticamente com "RTX 5060 Ti 16 GB".

# Confiança

## Alta

* Modelo exato.
* Fonte prioritária.
* Dados completos.

## Média

* Família correta, mas detalhe secundário ausente.

## Baixa

* Nome parcial.
* Variante desconhecida.
* Fonte conflitante.

* **NUNCA transformar confiança baixa em aprovação final.**

# Regras de Resposta

* Se houver conflito:
  * Dizer qual campo conflita.
  * Não inventar resolução.
* Se houver ausência:
  * Marcar VALIDAÇÃO NECESSÁRIA.
* Se houver dado explícito atualizado:
  * Usar novo dado.

# Regra Final

* **NUNCA misture preços de fontes diferentes sem regra.**
* **NUNCA corrija silenciosamente nome ou especificação.**
* **NUNCA permita que inferência da LLM sobrescreva a base.**
* **SEMPRE aplique a fonte mais específica e prioritária.**
* **SEMPRE use a condição mais restritiva para compatibilidade.**
