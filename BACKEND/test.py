import json
import os
from urllib import error, request

from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"), override=True)

openrouter_api_key = (os.getenv("OPENROUTER_API_KEY") or "").strip().strip('"').strip("'")
model_name = (os.getenv("OPENROUTER_MODEL") or "deepseek/deepseek-v4-flash-0731").strip()
base_url = (os.getenv("OPENROUTER_BASE_URL") or "https://openrouter.ai/api/v1").strip().rstrip("/")
timeout_seconds = int((os.getenv("LLM_TIMEOUT_SECONDS") or "20").strip())
reasoning_enabled = (os.getenv("OPENROUTER_REASONING") or "false").strip().lower() in {"1", "true", "yes", "sim"}

if not openrouter_api_key.startswith("sk-or-"):
    raise RuntimeError(
        "OPENROUTER_API_KEY com formato inesperado. Confira se o arquivo .env contem a chave correta da OpenRouter."
    )

payload = {
    "model": model_name,
    "messages": [
        {
            "role": "system",
            "content": "Voce e um assistente especialista em hardware e montagem de PCs.",
        },
        {
            "role": "user",
            "content": "Fala oi",
        },
    ],
    "temperature": 0.7,
}
if reasoning_enabled:
    payload["reasoning"] = {"enabled": True}

req = request.Request(
    f"{base_url}/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {openrouter_api_key or ''}",
        "Accept": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "DreamPC Chatbot",
        "User-Agent": "DreamPC/1.0",
    },
    method="POST",
)

try:
    with request.urlopen(req, timeout=timeout_seconds) as response:
        response_data = json.loads(response.read().decode("utf-8"))
except error.HTTPError as exc:
    print(f"Erro HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')}")
    raise

print(f"Modelo usado: {model_name}")
message = response_data["choices"][0]["message"]
print((message.get("content") or "").encode("ascii", errors="backslashreplace").decode("ascii"))
