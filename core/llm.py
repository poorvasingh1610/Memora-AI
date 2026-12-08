import ollama
from config import OLLAMA_MODEL


def check_ollama():
    """Returns (True, message) if Ollama is running and the model is installed."""
    try:
        models = ollama.list()
        names = [m.model for m in models.models]
        if not any(OLLAMA_MODEL in n for n in names):
            return False, f"Model {OLLAMA_MODEL} not found. Run: ollama pull {OLLAMA_MODEL}"
        return True, "Ollama is ready"
    except Exception as e:
        return False, f"Ollama is not running: {e}"


def ask_llm(prompt, json_mode=False):
    """Send one prompt to the local model and return the reply text."""
    kwargs = {}
    if json_mode:
        kwargs["format"] = "json"      # forces valid-looking JSON output
    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},    # 0 = same input gives same output (needed for testing)
        **kwargs,
    )
    return response["message"]["content"]