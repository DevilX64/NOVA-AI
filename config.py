import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "nova_ai")

    AI_ENGINE = os.getenv("AI_ENGINE", "ollama")
    OLLAMA_URL = os.getenv(
        "OLLAMA_URL",
        "http://localhost:11434"
    )
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")