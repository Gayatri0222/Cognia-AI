import os
from dotenv import load_dotenv

# Load settings from the .env file
load_dotenv()

# Read the Ollama configuration
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")

# Check whether required settings are available
if not OLLAMA_MODEL or not OLLAMA_BASE_URL:
    raise ValueError("Ollama configuration is missing. Please check your .env file.")
