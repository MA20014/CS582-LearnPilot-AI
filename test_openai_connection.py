
"""Live OpenAI API connection test."""

import os
from pathlib import Path
import tomllib

from openai import OpenAI


ROOT = Path(__file__).resolve().parent
SECRETS_FILE = ROOT / ".streamlit" / "secrets.toml"


def load_configuration():
    config = {}

    if SECRETS_FILE.exists():
        with open(SECRETS_FILE, "rb") as file:
            config = tomllib.load(file)

    key = config.get(
        "OPENAI_API_KEY",
        os.getenv("OPENAI_API_KEY", ""),
    )

    model = config.get(
        "OPENAI_MODEL",
        "gpt-4.1-mini",
    )

    return key, model


def main():
    api_key, model = load_configuration()

    if not api_key or api_key.startswith("PASTE_"):
        print("ERROR: Configure your OpenAI API key.")
        return

    client = OpenAI(
        api_key=api_key,
        timeout=45.0,
        max_retries=1,
    )

    try:
        response = client.responses.create(
            model=model,
            instructions="You are a helpful Python tutor.",
            input=(
                "Explain Python variables "
                "in two short sentences."
            ),
            max_output_tokens=120,
            store=False,
        )

        print("OpenAI API connection successful!")
        print("Model:", model)
        print("Response:")
        print(response.output_text)

    except Exception as error:
        print(
            "OpenAI connection failed:",
            type(error).__name__,
        )
        print(
            "Check API billing, permissions, "
            "model access, and internet connectivity."
        )


if __name__ == "__main__":
    main()
