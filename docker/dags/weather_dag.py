from datetime import timedelta
import pendulum
from airflow.decorators import dag, task
from pathlib import Path
import os, sys
from dotenv import load_dotenv
import pandas as pd

import sys

sys.path.insert(0, '/opt/airflow')  # suba um nível, onde src está
from src.extract_data import extract_weather_data
from src.transform_data import data_transformation_pipeline
from src.load_data import load_weather_data


# Carrega variáveis de ambiente do .env
env_path = Path(__file__).resolve().parent.parent / 'config' / '.env'
load_dotenv(env_path)

API_KEY = os.getenv("API_KEY")
url = f"https://api.openweathermap.org/data/2.5/weather?q=Sao Paulo,BR&units=metric&appid={API_KEY}"

# Argumentos padrão do DAG
DEFAULT_ARGS = {
    "owner": "borge",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": False,
}

# Diretório de dados e arquivo temporário
DATA_PATH = Path('/opt/airflow/data')
TEMP_FILE = DATA_PATH / 'temp_data.parquet'
DATA_PATH.mkdir(parents=True, exist_ok=True)

# DAG principal
@dag(
    dag_id="weather_pipeline",
    default_args=DEFAULT_ARGS,
    description="ETL de clima para São Paulo",
    start_date=pendulum.datetime(2026, 1, 1, tz="America/Sao_Paulo"),
    schedule=None #timedelta(minutes=5),
    catchup=False,
    tags=["weather", "etl"]
)
def weather_etl():
    
    @task()
    def extract_task():
        """Extrai dados da API de clima"""
        return extract_weather_data(url)

    @task()
    def transform_task():
        """Transforma os dados e salva parquet temporário"""
        df = data_transformation_pipeline()
        df.to_parquet(TEMP_FILE, index=False)
        return str(TEMP_FILE)  # retorna caminho para load_task

    @task()
    def load_task(parquet_path: str):
        """Carrega os dados no Postgres"""
        df = pd.read_parquet(parquet_path)
        load_weather_data("sp_weather", df)

    # Encadeamento das tasks usando XCom
    parquet_path = transform_task()
    load_task(parquet_path)
    extract_task() >> parquet_path


# Instancia a DAG
weather_etl()
