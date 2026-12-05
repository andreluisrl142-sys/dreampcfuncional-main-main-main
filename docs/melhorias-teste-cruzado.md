# Melhorias a partir do Teste Cruzado

Relatório recebido: avaliação do DreamPC feita por Henrique Borghi Machado, Kendrick Henrique Vescovi Xavier e Lorena Silva Zanelato em 13/11/2026, sobre a versão enviada em `dreamPC.zip`.

O relatório testou uma versão antiga. Parte dos problemas já tinha sido corrigida antes desta etapa; o restante foi corrigido agora. A segurança veio primeiro, como pede a especificação.

## Resumo

| Item do relatório | Prioridade no relatório | Situação |
|---|---|---|
| S01 Rota `/catalog/rebuild` sem login | Alta (crítico) | **Corrigido agora** |
| S07 `debug=True` e CORS liberado | Alta | **Corrigido agora** |
| S02 / P06 Validação só no front-end, erro 500 com JSON fora do padrão | Alta | **Corrigido agora** |
| P02 SSD vazio validado como "Compatível" | Alta | **Corrigido agora** |
| P03 Calculadora aceita valores negativos | Alta | **Corrigido agora** |
| P05 Falha do Chart.js apaga a tabela | Média | **Corrigido agora** |
| "Compatible" genérico (só confere socket) | Média | **Corrigido agora** |
| Preço só com "$" e total sem a fonte | Baixa | **Corrigido agora** |
| P01 Dez links de compra com erro 404 | Média | Já corrigido antes |
| P04 Headroom da tela diferente do usado na conta | Média | Já corrigido antes |
| README e instruções de instalação | Média | Já corrigido antes (item 9) |
| URL da API fixa em `127.0.0.1:5000` | Média | Já corrigido antes |
| P07 Rolagem lateral no celular (RAM e SSD) | Média | Já corrigido antes |
| Mistura de inglês e português, erro "gargalooooo" | Baixa | Já corrigido antes |
| P08 Montagem por orçamento incompleta | Média | **Não implementado** (justificativa abaixo) |

## Como mostrar o "antes"

O "antes" é o commit `1aa728b`, a última versão antes destas correções.

```bash
git switch --detach 1aa728b     # volta para a versão antiga
python tasks.py run             # sobe o servidor antigo
# ... demonstrar ...
git checkout -- BACKEND/catalogo_local.db   # o rebuild antigo altera o banco; desfaz
git switch main                 # volta para a versão corrigida
python tasks.py run
```

Para as falhas do servidor, com o servidor rodando, abra outro terminal e rode:

```bash
python tools/demo_seguranca.py
```

O script repete os ataques do relatório e mostra `[OK]` ou `[FALHA]` em cada um. Na versão antiga aparece `FALHA`; na corrigida, tudo `OK`. As mesmas checagens também estão nos testes automáticos (`BACKEND/test_security.py`), que o GitHub Actions roda a cada push.

## Corrigido agora

### S01 Rota administrativa sem login (crítico)

- **Antes:** `POST /catalog/rebuild` sem nenhuma credencial respondia 200 e recriava o banco.
- **Depois:** a rota só funciona com o token da variável `ADMIN_TOKEN`, enviado no cabeçalho `Authorization: Bearer <token>`. Sem `ADMIN_TOKEN` configurado, a rota fica desligada (403). Token errado ou ausente dá 401. O token é comparado com `hmac.compare_digest`, que não revela pelo tempo de resposta quantos caracteres estão certos.
- **Onde:** `BACKEND/app.py`, função `catalog_rebuild`.

### S07 Configuração de produção

- **Debug, antes:** `app.run(debug=True)` fixo no código. Com debug ligado, um erro mostra o stack trace e o console interativo do Werkzeug.
- **Debug, depois:** desligado por padrão; só liga com `FLASK_DEBUG=1`.
- **CORS, antes:** `CORS(app)` aceitava qualquer origem. Qualquer site podia chamar o `/chat` e gastar a nossa chave de IA.
- **CORS, depois:** aceita só `www.mydreampc.com.br`, `mydreampc.com.br` e o servidor local. A lista pode ser trocada pela variável `ALLOWED_ORIGINS`.
- **Extra:** o servidor agora envia `X-Frame-Options: DENY`, `Content-Security-Policy: frame-ancestors 'none'`, `X-Content-Type-Options: nosniff` e `Referrer-Policy`. Assim nenhum outro site consegue embutir o DreamPC numa página dele.

### S02 / P06 Validação no back-end

- **Antes:** `{"message": 123}` ou `["teste"]` em `/simulate/analyze` davam erro 500 (`.strip()` em número, `.get()` em lista). Também não havia limite de tamanho: uma mensagem de 200 mil caracteres ia inteira para a IA, que cobra por token.
- **Depois:** `/chat`, `/chat/reset` e `/simulate/analyze` conferem se o corpo é um objeto JSON e se a mensagem é texto, com no máximo 2.000 caracteres. Fora disso respondem 400 com uma mensagem clara. Corpos acima de 64 KB são recusados com 413 antes de qualquer processamento.

### P02 SSD vazio aparecia como "Compatível"

- **Antes:** com a placa X570 e o SSD em "— select —", a tela dizia "Compatível, SSD SATA funciona normalmente". A causa: `Number("")` vale `0`, que é o código de SSD SATA.
- **Depois:** o campo vazio é tratado antes da conversão, e a tela pede "Select a motherboard and an SSD."
- **Demonstração:** `compatibilidadeSSD.html`, escolher X570 e deixar o SSD vazio.

### P03 Calculadora de gargalo aceitava valores inválidos

- **Antes:** frequência de RAM `-1` mudava o resultado, e score customizado `-10` gerava gargalo de 121%. O HTML marcava o campo como inválido, mas o JavaScript calculava mesmo assim.
- **Depois:** o JavaScript confere os limites `min`/`max` de cada campo e exige scores positivos. Com valor inválido, não calcula e mostra qual campo corrigir.
- **Demonstração:** `calculaGargalo.html`, digitar `-1` na frequência e clicar em calcular.

### P05 Falha do Chart.js apagava a tabela

- **Antes:** sem acesso à CDN do Chart.js, `renderChart()` lançava `Chart is not defined` e a tabela, montada depois, ficava vazia.
- **Depois:** a tabela é montada antes do gráfico, e o gráfico só é desenhado se o Chart.js tiver carregado.
- **Demonstração:** no DevTools, aba Network, bloquear `cdn.jsdelivr.net` (botão direito > *Block request domain*), recarregar e calcular. A tabela aparece com as 5 linhas.

### "Compatible" genérico na tela inicial

- **Antes:** a tela só comparava o socket. Ryzen 5 5500 + X570 (AM4) + DDR5 6000 aparecia como "Compatible", mas AM4 não aceita DDR5.
- **Depois:** um card novo, "Memory (RAM)", confere o tipo de memória pela plataforma (AM4, LGA1151 e LGA1200 usam DDR4; AM5 usa DDR5). Para LGA1700, que tem placas dos dois tipos, ele avisa para conferir o modelo da placa. O card fica verde, amarelo ou vermelho, e o card de socket passou a dizer só que o socket bate. A regra fica em `FRONT_END/DDRcompative.js` (função `verificarDDR`), testada em `BACKEND/test_ram_compat.py`.
- **Automático:** os cards de socket e de memória atualizam sozinhos assim que o usuário escolhe a memória, a placa-mãe ou o processador, sem precisar clicar em "Run Compatibility Check". Antes, nada aparecia até o clique.
- **Demonstração:** tela inicial, Ryzen 5 5500 + X570 + 32GB DDR5 6000 (fica vermelho na hora), depois trocar para 16GB DDR4 3200 (fica verde).

### Preço sem moeda e total sem a fonte

- **Antes:** "$ 703", sem dizer se era dólar ou real nem o que entrava na soma.
- **Depois:** "US$ 703" e, embaixo, "reference prices in US dollars, power supply not included".

## Já corrigido antes desta etapa

- **P01 Links de compra:** os dez botões de `buy_amazon.html` apontam para páginas que existem (`nvidia.html`, `SSD.html`, `fonte.html` etc.).
- **P04 Headroom:** o campo editável foi removido. A margem da fonte agora é automática (30 a 35%) e a tela mostra a mesma faixa que a conta usa.
- **README e instalação:** o relatório pedia instruções. Agora há README com 4 comandos (`python tasks.py install/setup/run`), `.env.example` comentado e explicação de cada variável.
- **URL da API fixa:** o chatbot usa o próprio endereço do site quando é servido pelo Flask ou pela Vercel, e só cai em `127.0.0.1:5000` quando a página é aberta direto do disco.
- **P07 Rolagem lateral no celular:** as páginas de RAM e SSD usam `box-sizing: border-box`, e o teste `test_mobile_layout.py` confere o viewport e a escala das páginas. Mostrar no celular, em `www.mydreampc.com.br`.
- **Idioma e erro de digitação:** a interface foi padronizada em inglês, e o título "Calculadora de gargalooooo" foi corrigido.
- **Projeto não hospedado:** agora está em https://www.mydreampc.com.br, com publicação automática pela Vercel.

## Não implementado, com justificativa

### P08 Montagem de PC por orçamento incompleta

O relatório mostrou que "Monte um PC de 5000 reais" em `/simulate/analyze` devolvia peças sem preço, total nulo e uma fonte menor que a calculada.

Decidimos **não implementar** a montagem por orçamento, por três motivos:

1. **Mudança de escopo.** Depois da versão testada, o chatbot passou a ser um **consultor técnico**: responde dúvidas de compatibilidade, VRM, fonte, airflow e diagnóstico, e por regra não monta builds nem calcula orçamento. A rota `/simulate/analyze` não é chamada por nenhuma página do site; ficou só como ferramenta interna.
2. **Falta de dado confiável.** Fechar um PC dentro de um orçamento exige preço atualizado de todas as peças. O catálogo não tem preço para todas, e preços mudam toda semana. Inventar ou estimar o total seria pior do que não mostrar, porque o usuário confiaria num número errado.
3. **O risco que importava foi tratado.** A parte perigosa dessa rota (erro 500 com entrada inválida e mensagens sem limite de tamanho) foi corrigida em S02/P06.

O que consideramos: filtrar só peças com preço, como o relatório sugeriu, deixaria poucas opções por categoria e montagens ruins. Se a funcionalidade voltar, o caminho é integrar uma fonte de preços atualizada antes.

### Termos técnicos sem explicação ("headroom", "score")

Atendido em parte. "Headroom" virou um texto fixo com a faixa usada ("automatic headroom 30-35%"), e o score aparece só na calculadora de gargalo, onde é o próprio dado de entrada. Não criamos um glossário: o público principal do site já monta PCs e conhece esses termos. Fica como melhoria futura.
