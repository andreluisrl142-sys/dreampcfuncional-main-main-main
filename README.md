# DreamPC

Site para montar e conferir PCs: páginas de peças (processador, placa-mãe, memória, SSD, fonte, gabinete, cooler, placa de vídeo), calculadora de gargalo, verificação de compatibilidade e um chatbot consultor técnico que responde dúvidas de montagem usando IA.

**Site no ar:** https://www.mydreampc.com.br

- **Front-end:** HTML, CSS e JavaScript (pasta `FRONT_END/`)
- **Back-end:** Python + Flask (pasta `BACKEND/`), que serve o site e a rota `/chat`
- **IA:** OpenRouter ou Groq, configurados por chave de API
- **Dados:** catálogo local em SQLite (`BACKEND/catalogo_local.db`) e base de conhecimento em `BACKEND/knowledge/`

## Como rodar

Pré-requisito: [Python 3.10 ou mais novo](https://www.python.org/downloads/) instalado.

```bash
git clone https://github.com/andreluisrl142-sys/dreampcfuncional-main-main-main.git
cd dreampcfuncional-main-main-main

python tasks.py install   # 1. instala as dependências
python tasks.py setup     # 2. cria o arquivo BACKEND/.env
                          #    -> abra BACKEND/.env e cole sua chave do OpenRouter ou Groq
python tasks.py run       # 3. sobe o projeto
```

Abra **http://127.0.0.1:5000** no navegador. Para parar, use `Ctrl+C` no terminal.

Sem chave de API o site abre normalmente; só o chatbot não consegue chamar a IA.

> No Linux ou macOS, se `python` não existir, use `python3` nos comandos.

## Todos os comandos

| Comando | O que faz |
|---|---|
| `python tasks.py install` | Instala as dependências do `requirements.txt` com o pip |
| `python tasks.py setup` | Cria `BACKEND/.env` a partir de `BACKEND/.env.example` (não sobrescreve se já existir) |
| `python tasks.py run` | Sobe o servidor Flask em `http://127.0.0.1:5000` |
| `python tasks.py test` | Roda todos os testes automatizados (`BACKEND/test_*.py`) |
| `python tasks.py check` | Compila o código e confere se a chave de API foi preenchida |

Os comandos estão definidos em [`tasks.py`](tasks.py). Usamos Python em vez de Makefile ou scripts `.sh`/`.ps1` para que funcionem iguais no Windows, Linux e macOS.

**E o "construir"?** O projeto não tem etapa de build local: o back-end é Python, que roda direto sem compilar, e o front-end é HTML, CSS e JavaScript puros, sem bundler. A construção para produção é feita pela Vercel a cada push (veja [Publicação automática](#publicação-automática-vercel)).

### Alternativa: subir o servidor sem o `tasks.py`

O `python tasks.py run` faz exatamente isto:

```bash
cd BACKEND
python run_chatbot.py
```

Também funciona `python app.py` dentro de `BACKEND`. No Linux e no macOS, o nome da pasta precisa ser `BACKEND`, em maiúsculas.

## Variáveis de ambiente

Ficam em `BACKEND/.env`, que **não** vai para o GitHub (está no `.gitignore`). O modelo é o [`BACKEND/.env.example`](BACKEND/.env.example).

| Variável | Obrigatória | Descrição |
|---|---|---|
| `LLM_PROVIDER` | não | `openrouter` (padrão quando há chave do OpenRouter) ou `groq` |
| `OPENROUTER_API_KEY` | uma das duas | Chave do OpenRouter, começa com `sk-or-` |
| `GROQ_API_KEY` | uma das duas | Chave do Groq, começa com `gsk_` |
| `OPENROUTER_MODEL` / `GROQ_MODEL` | não | Modelo usado pelo chatbot |
| `ADMIN_TOKEN` | não | Libera a rota administrativa `POST /catalog/rebuild` (cabeçalho `Authorization: Bearer <token>`). Sem ele, a rota fica desligada |
| `ALLOWED_ORIGINS` | não | Sites que podem chamar a API (CORS). Padrão: o domínio oficial e o servidor local |
| `FLASK_DEBUG` | não | `1` liga o modo debug, só para desenvolvimento local. Padrão: desligado |

## Segurança

- A rota administrativa exige token, e o modo debug vem desligado.
- O CORS só aceita o domínio oficial, e o servidor envia cabeçalhos que impedem outro site de embutir o DreamPC.
- As rotas do chat e da simulação validam o JSON e limitam a mensagem a 2.000 caracteres.
- `python tools/demo_seguranca.py` repete os testes de segurança do Teste Cruzado contra o servidor local.

As melhorias feitas a partir do Teste Cruzado, com o antes e o depois, estão em [`docs/melhorias-teste-cruzado.md`](docs/melhorias-teste-cruzado.md).

## Automação

### Testes automatizados

O projeto tem mais de 100 testes com `unittest` (biblioteca padrão do Python). Eles cobrem cálculo de fonte, gargalo, compatibilidade, seleção de peças, memória da conversa, idioma da resposta e o comportamento do chat quando a IA demora ou falha.

```bash
python tasks.py test
```

### Integração contínua (GitHub Actions)

O arquivo [`.github/workflows/tests.yml`](.github/workflows/tests.yml) roda os testes automaticamente **a cada push e a cada pull request na `main`**. O GitHub cria uma máquina Linux, instala o Python e as dependências (`python tasks.py install`) e roda `python tasks.py test`. O resultado aparece na aba **Actions** do repositório e como ✓ ou ✗ ao lado de cada commit.

### Publicação automática (Vercel)

O projeto está ligado à Vercel. A cada push na `main`, a Vercel lê o [`vercel.json`](vercel.json), instala o `requirements.txt` e publica o [`app.py`](app.py) da raiz como função Python, que importa o Flask de `BACKEND/app.py`. As chaves de API ficam nas variáveis de ambiente do painel da Vercel, não no código.

Caminho do código até o site no ar:

```
git push  ->  GitHub  ->  GitHub Actions (testes)
                     ->  Vercel (build + deploy)  ->  www.mydreampc.com.br
```

## Estrutura

```
.
├── app.py                  # entrada usada pela Vercel
├── tasks.py                # comandos do projeto (install, setup, run, test, check)
├── requirements.txt        # dependências Python
├── vercel.json             # configuração da publicação
├── .github/workflows/      # integração contínua
├── docs/                   # melhorias do Teste Cruzado
├── tools/                  # scripts auxiliares (demo de segurança)
├── BACKEND/
│   ├── app.py              # aplicação Flask (rotas, chat, integração com a IA)
│   ├── run_chatbot.py      # sobe o servidor local
│   ├── knowledge/          # base de conhecimento usada pelo chatbot (RAG)
│   ├── catalogo_local.db   # catálogo de peças (SQLite)
│   └── test_*.py           # testes automatizados
└── FRONT_END/              # páginas HTML, CSS e JavaScript
```