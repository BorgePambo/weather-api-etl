import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import os
from pathlib import Path
from dotenv import load_dotenv
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

env_path = Path(__file__).resolve().parent.parent / "config" / ".env"
load_dotenv(env_path)

user = os.getenv("POSTGRES_USER")
password = quote_plus(os.getenv("POSTGRES_PASSWORD"))
database = os.getenv("DATABASE_NAME")
host = "host.docker.internal"
port = 5432


def get_engine():
    logging.info("Criando engine de conexão com Postgres")
    return create_engine(
        f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"
    )


engine = get_engine()


def load_weather_data(table_name: str, df):
    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="append",
        index=False,
        chunksize=1000,
        method="multi"
    )

    logging.info(f"Dados inseridos na tabela {table_name} com sucesso 🚀")

    df_check = pd.read_sql(
        f"SELECT COUNT(*) AS total FROM {table_name}",
        con=engine
    )
    logging.info(f'Total de registro ba tabela {len(df_check)}\n')
