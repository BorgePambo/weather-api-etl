import requests
import json
from pathlib import Path
import logging
import os

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)



def extract_weather_data(url: str) -> dict | None:
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as e:
        logging.error(f"Erro na requisição: {e}")
        return None

    if not data:
        logging.warning("Nenhum dado retornado pela API.")
        return None

    BASE_DIR = Path('/opt/airflow/data')
    BASE_DIR.mkdir(parents=True, exist_ok=True)

    output_path = BASE_DIR / 'weather_data.json'

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    logging.info(f"Dados de clima extraídos e salvos com sucesso em {output_path}")

    return data


