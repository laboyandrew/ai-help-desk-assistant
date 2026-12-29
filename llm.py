"""Sends questions to a local AI model through Ollama and returns the answer."""

import json
import os
import urllib.error
import urllib.request

URL = "http://localhost:11434/api/chat"
MODEL = os.environ.get("HELPDESK_MODEL", "llama3.2")


class ModelError(Exception):
    """Raised when the AI model can't be reached or gives a bad answer."""


def ask(instructions, message, schema):
    """Ask the model a question. The schema forces the reply into a set shape."""
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": message},
        ],
        "format": schema,
        "stream": False,
        "keep_alive": "30m",  # stay loaded so later tickets are faster
        "options": {"temperature": 0, "num_predict": 400},  # stop runaway answers
    }
    request = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            reply = json.load(response)
        return json.loads(reply["message"]["content"])
    except urllib.error.HTTPError as error:
        raise ModelError(f"Ollama error {error.code}. Did you run: ollama pull {MODEL}") from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise ModelError("Can't reach Ollama. Make sure the app is open.") from error
    except (KeyError, json.JSONDecodeError) as error:
        raise ModelError("The model gave an answer that couldn't be read.") from error
