# Indianos Remaster Web
 
Chat com IA (Gemini) no navegador: conversa, análise de foto, criação de imagem e voz.
 
## Rodar no PC
    pip install -r requirements.txt
    python app.py
 
Precisa da variável de ambiente `GEMINI_KEY_1`. Abra http://127.0.0.1:5000
 
## Publicar no Render
- Build: `pip install -r requirements.txt`
- Start: `gunicorn app:app --timeout 120`
- Environment: adicione `GEMINI_KEY_1` com a sua chave
 #houve uso de ia neste repositorio para produtividade maior e mais rapida
