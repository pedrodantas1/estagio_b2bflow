import logging
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from supabase import create_client

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

REQUIRED_ENV_VARS = [
    "SUPABASE_URL",
    "SUPABASE_KEY",
    "ZAPI_INSTANCE_ID",
    "ZAPI_TOKEN",
    "ZAPI_CLIENT_TOKEN",
]

ZAPI_SEND_TEXT_URL_TEMPLATE = (
    "https://api.z-api.io/instances/{instance_id}/token/{token}/send-text"
)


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
    logger.info("Buscando contatos no Supabase.")
    supabase = create_client(config["SUPABASE_URL"], config["SUPABASE_KEY"])

    try:
        response = (
            supabase.table("contatos").select("nome, telefone").limit(3).execute()
        )
    except Exception as error:
        raise RuntimeError(f"Erro ao buscar contatos no Supabase: {error}") from error

    logger.info(f"{len(response.data)} contato(s) encontrado(s).")
    return response.data


def build_zapi_url(config):
    return ZAPI_SEND_TEXT_URL_TEMPLATE.format(
        instance_id=config["ZAPI_INSTANCE_ID"],
        token=config["ZAPI_TOKEN"],
    )


def send_message(phone, message, zapi_url, client_token):
    headers = {
        "Content-Type": "application/json",
        "Client-Token": client_token,
    }

    payload = {
        "phone": phone,
        "message": message,
    }

    try:
        logger.info(f"Enviando mensagem para {phone}.")
        response = requests.post(zapi_url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
    except requests.RequestException as error:
        status_code = getattr(error.response, "status_code", "sem status")
        response_text = getattr(error.response, "text", "sem resposta")
        raise RuntimeError(
            f"Erro ao enviar mensagem pela Z-API. "
            f"Status: {status_code}. Resposta: {response_text}"
        ) from error

    logger.info(f"Mensagem enviada com sucesso para {phone}.")
    return response.json()


def build_message(contact_name):
    return f"Olá, {contact_name}. Tudo bem com você?"


def main():
    logger.info("Iniciando fluxo de envio.")
    config = load_config()
    contacts = get_contacts(config)
    zapi_url = build_zapi_url(config)

    if not contacts:
        logger.info("Nenhum contato encontrado para envio.")
        return

    for contact in contacts:
        name = contact.get("nome")
        phone = contact.get("telefone")

        if not name or not phone:
            logger.error(f"Contato ignorado por falta de nome ou telefone: {contact}")
            continue

        message = build_message(name)

        try:
            send_message(phone, message, zapi_url, config["ZAPI_CLIENT_TOKEN"])
        except RuntimeError as error:
            logger.error(f"Falha ao enviar mensagem para {phone}: {error}")

    logger.info("Fluxo de envio finalizado.")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        print(f"Erro: {error}")
        raise SystemExit(1)
