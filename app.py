import os
import time

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024  # limite de upload

# As chaves vêm de variáveis de ambiente. NUNCA escreva a chave no código.
CHAVES = [v for v in (os.environ.get(f"GEMINI_KEY_{i}") for i in range(1, 11)) if v]
MODELOS = ["gemini-3.1-flash-lite", "gemini-3.1-pro-preview"]

PERSONALIDADE = (
    "Você é o Indianos Remaster, um assistente de IA. Responda em português do Brasil, "
    "de forma clara e direta. Você está num site: não controla o computador de ninguém."
)

# Limite simples pra ninguém gastar toda a sua cota
LIMITE_POR_MINUTO = 20
acessos = []


def chamar_gemini(contents):
    for chave in CHAVES:
        for modelo in MODELOS:
            try:
                r = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                    headers={"x-goog-api-key": chave},
                    json={"systemInstruction": {"parts": [{"text": PERSONALIDADE}]}, "contents": contents},
                    timeout=40,
                )
                if r.status_code == 200:
                    return r.json()["candidates"][0]["content"]["parts"][0]["text"]
                print(f"[API] {modelo}: HTTP {r.status_code}")
            except (requests.RequestException, KeyError, IndexError, ValueError) as e:
                print(f"[API] {modelo}: {type(e).__name__}")
    return None


@app.get("/")
def inicio():
    return render_template("index.html")


@app.post("/chat")
def chat():
    agora = time.time()
    acessos[:] = [t for t in acessos if agora - t < 60]
    if len(acessos) >= LIMITE_POR_MINUTO:
        return jsonify(erro="Muita gente usando agora. Espere um minuto."), 429
    acessos.append(agora)

    dados = request.get_json(silent=True) or {}
    texto = str(dados.get("texto", "")).strip()[:4000]
    imagem = dados.get("imagem")
    if not texto and not imagem:
        return jsonify(erro="Mensagem vazia."), 400

    # O histórico fica no navegador de cada pessoa, então um não vê a conversa do outro
    contents = [
        {"role": "model" if m.get("role") == "model" else "user",
         "parts": [{"text": str(m.get("text", ""))[:4000]}]}
        for m in dados.get("historico", [])[-10:]
    ]
    partes = [{"text": texto or "Explique o que aparece nesta imagem."}]
    if imagem:
        partes.append({"inlineData": {"mimeType": imagem.get("tipo"), "data": imagem.get("dados")}})
    contents.append({"role": "user", "parts": partes})

    resposta = chamar_gemini(contents)
    if not resposta:
        return jsonify(erro="A IA está indisponível agora."), 503
    return jsonify(resposta=resposta)


if __name__ == "__main__":
    app.run(debug=False)
