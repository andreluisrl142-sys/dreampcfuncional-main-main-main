"""Comandos automatizados do projeto DreamPC.

Uso (funciona igual no Windows, Linux e macOS):

    python tasks.py install   # instala as dependencias
    python tasks.py setup     # cria BACKEND/.env a partir do modelo
    python tasks.py run       # sobe o site + chatbot em http://127.0.0.1:5000
    python tasks.py test      # roda todos os testes automatizados
    python tasks.py check     # confere o .env e compila o codigo
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "BACKEND"
ENV_FILE = BACKEND / ".env"
ENV_EXAMPLE = BACKEND / ".env.example"


def run(command, cwd=ROOT):
    print(f"> {' '.join(command)}", flush=True)
    return subprocess.call(command, cwd=cwd)


def install():
    return run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])


def setup():
    if ENV_FILE.exists():
        print("BACKEND/.env ja existe; nada foi alterado.")
        return 0
    shutil.copyfile(ENV_EXAMPLE, ENV_FILE)
    print("BACKEND/.env criado. Abra o arquivo e preencha sua chave de API.")
    return 0


def start():
    if not ENV_FILE.exists():
        print("Aviso: BACKEND/.env nao existe. Rode 'python tasks.py setup' para o chatbot funcionar.")
    print("Abra http://127.0.0.1:5000 no navegador (Ctrl+C para parar).")
    return run([sys.executable, "run_chatbot.py"], cwd=BACKEND)


def test():
    return run([sys.executable, "-m", "unittest", "discover", "-p", "test_*.py", "-v"], cwd=BACKEND)


def check():
    code = run([sys.executable, "-m", "compileall", "-q", "BACKEND", "app.py"])
    if not ENV_FILE.exists():
        print("Falta BACKEND/.env (rode 'python tasks.py setup').")
        return 1
    content = ENV_FILE.read_text(encoding="utf-8")
    has_key = any(
        line.split("=", 1)[1].strip().strip('"').strip("'")
        for line in content.splitlines()
        if line.startswith(("OPENROUTER_API_KEY=", "GROQ_API_KEY="))
    )
    print("Chave de API encontrada." if has_key else "Nenhuma chave de API preenchida no BACKEND/.env.")
    return code or (0 if has_key else 1)


COMMANDS = {"install": install, "setup": setup, "run": start, "test": test, "check": check}


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(2)
    sys.exit(COMMANDS[sys.argv[1]]())
