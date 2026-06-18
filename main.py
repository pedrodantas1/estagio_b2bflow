import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

REQUIRED_ENV_VARS = [
    "SUPABASE_URL",
    "SUPABASE_KEY",
    # "ZAPI_INSTANCE_ID",
    # "ZAPI_TOKEN",
    # "ZAPI_CLIENT_TOKEN",
]


def load_config():
    env_path = Path(".env")

    if not env_path.exists():
        raise RuntimeError(
            "Arquivo .env nao encontrado. Crie um .env baseado no .env.example."
        )

    load_dotenv(env_path)

    missing_vars = [
        var_name for var_name in REQUIRED_ENV_VARS if not os.getenv(var_name)
    ]

    if missing_vars:
        missing = ", ".join(missing_vars)
        raise RuntimeError(f"Variaveis obrigatorias ausentes no .env: {missing}")

    config = {}

    for var_name in REQUIRED_ENV_VARS:
        config[var_name] = os.environ[var_name]

    return config


def get_contacts(config):
    supabase = create_client(config["SUPABASE_URL"], config["SUPABASE_KEY"])

    try:
        response = (
            supabase.table("contatos").select("nome, telefone").limit(3).execute()
        )
    except Exception as error:
        raise RuntimeError(f"Erro ao buscar contatos no Supabase: {error}") from error

    return response.data


def main():
    config = load_config()
    contacts = get_contacts(config)

    if not contacts:
        print("Nenhum contato encontrado para envio.")
        return

    print(f"{len(contacts)} contato(s) encontrado(s):")

    for contact in contacts:
        print(f"- {contact['nome']} ({contact['telefone']})")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        print(f"Erro: {error}")
        raise SystemExit(1)
