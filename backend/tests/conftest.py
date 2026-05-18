import os

# Doit être défini avant tout import de l'application
os.environ.setdefault("LLM_PROVIDER", "mock")
os.environ.setdefault("ANTHROPIC_API_KEY", "test")
