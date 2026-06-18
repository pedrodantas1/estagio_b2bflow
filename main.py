import os
from pathlib import Path

from dotenv import load_dotenv


REQUIRED_ENV_VARS = [
    "SUPABASE_URL",
    "SUPABASE_KEY",
    "ZAPI_INSTANCE_ID",
    "ZAPI_TOKEN",
    "ZAPI_CLIENT_TOKEN",
]


def load_config():
    env_path = Path(".env")

    if not env_path.exists():
        raise RuntimeError("Arquivo .env nao encontrado. Crie um .env baseado no .env.example.")

    load_dotenv(env_path)

    missing_vars = [var_name for var_name in REQUIRED_ENV_VARS if not os.getenv(var_name)]

    if missing_vars:
        missing = ", ".join(missing_vars)
        raise RuntimeError(f"Variaveis obrigatorias ausentes no .env: {missing}")

    config = {}

    for var_name in REQUIRED_ENV_VARS:
        config[var_name] = os.environ[var_name]

    return config


def main():
    load_config()
    print("Configuracao carregada com sucesso.")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        print(f"Erro de configuracao: {error}")
        raise SystemExit(1)
