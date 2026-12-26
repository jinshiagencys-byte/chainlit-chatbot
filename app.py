"""Chatbot Chainlit alimenté par TokenHarbor (DeepSeek) — clé réutilisée depuis cet environnement.

La config du provider (URL + clé API + modèle) est lue depuis
.cline/data/settings/providers.json, la même source que l'assistant Cline/kilo.
"""

import json
from pathlib import Path

import chainlit as cl
from openai import OpenAI

# ---------------------------------------------------------------------------
# Configuration TokenHarbor (OpenAI-compatible)
# ---------------------------------------------------------------------------
PROVIDERS_FILE = Path("/teamspace/studios/this_studio/.cline/data/settings/providers.json")


def _load_tokenharbor_settings() -> dict:
    """Récupère la config tokenharbor (clé, base URL, modèle) depuis l'environnement."""
    with open(PROVIDERS_FILE, encoding="utf-8") as f:
        data = json.load(f)
    return data["providers"]["tokenharbor"]["settings"]


_settings = _load_tokenharbor_settings()
_client = OpenAI(api_key=_settings["apiKey"], base_url=_settings["baseUrl"])
MODEL = _settings["model"]  # ex : deepseek-v4-flash:free

SYSTEM_PROMPT = (
    "Tu es un assistant IA sympathique, clair et concis. "
    "Tu réponds toujours en français, sauf demande contraire."
)
MAX_HISTORY = 20  # nombre max de messages (user + assistant) conservés en mémoire


# ---------------------------------------------------------------------------
# Chainlit
# ---------------------------------------------------------------------------
@cl.on_chat_start
async def on_chat_start() -> None:
    """Initialise l'historique de conversation pour ce thread."""
    cl.user_session.set("history", [])


@cl.on_message
async def on_message(message: cl.Message) -> None:
    # --- Mémoire de conversation ---
    history = cl.user_session.get("history", [])
    history.append({"role": "user", "content": message.content})
    history = history[-MAX_HISTORY:]

    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]

    # --- Réponse en streaming ---
    msg = cl.Message(content="")
    await msg.send()

    full_response = ""
    try:
        stream = _client.chat.completions.create(
            model=MODEL,
            messages=messages,
            stream=True,
        )
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta and delta.content:
                full_response += delta.content
                await msg.stream_token(delta.content)
    except Exception as e:  # noqa: BLE001 — affichage d'une erreur lisible dans le chat
        await msg.stream_token(f"\n\n⚠️ **Erreur** : {type(e).__name__} — {e}")
    finally:
        await msg.update()

    # --- Mémoriser la réponse de l'assistant ---
    if full_response:
        history.append({"role": "assistant", "content": full_response})
        cl.user_session.set("history", history[-MAX_HISTORY:])

