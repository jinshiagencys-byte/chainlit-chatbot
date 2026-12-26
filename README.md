# Chainlit Chatbot 🤖

Chatbot conversationnel **Chainlit** propulsé par **DeepSeek** (via TokenHarbor), avec streaming et mémoire de conversation.

## ✨ Fonctionnalités

- Réponses en **français** en **temps réel** (streaming)
- **Mémoire de conversation** (20 derniers messages du fil)
- Interface web Chainlit moderne
- Exposé publiquement via un tunnel Cloudflare

## 🚀 Démarrage rapide

```bash
# 1. Créer l'environnement (avec uv ou pip)
uv venv chat-env --python 3.12
uv pip install --python chat-env/bin/python chainlit openai

# 2. Configurer la clé API (TokenHarbor, OpenAI-compatible)
#    Créer un provider dans .cline/data/settings/providers.json :
#    { "providers": { "tokenharbor": { "settings": {
#        "apiKey": "thk_live_...", "baseUrl": "https://tokenharbor.ai/v1",
#        "model": "deepseek-v4-flash:free" } } } }

# 3. (Requis) Copier le frontend Chainlit en fichiers réels
#    Les packages installés via uv sont symlinkés vers son cache,
#    ce qui casse la vérification de sécurité des assets (page blanche) :
mkdir -p public/build
cp -rL chat-env/lib/python3.12/site-packages/chainlit/frontend/dist/. public/build/

# 4. Lancer
chat-env/bin/chainlit run app.py -w --headless --host 127.0.0.1 --port 8000

# 5. (Optionnel) Tunnel public
./cloudflared tunnel --url http://localhost:8000
```

## 📁 Structure

```
chainlit-chatbot/
├── app.py           # Le chatbot (lecture de la clé depuis .cline/ à la racine du studio)
├── chainlit.md      # Écran d'accueil
├── .chainlit/       # Configuration Chainlit
└── public/build/    # Frontend (copie réelle, voir étape 3)
```

## ⚠️ Note

- La clé API n'est **jamais stockée dans ce dépôt** — elle est lue à l'exécution depuis le fichier de configuration du studio.
- L'URL du tunnel Cloudflare change à chaque redémarrage de `cloudflared`.
