import pandas as pd
from pathlib import Path
import json
import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


path_name = Path(__file__).resolve().parent.parent / 'data' / 'weather_data.json'

columns_names_to_drop = ['wather', 'wather_icon', 'sys.type']


columns_name_to_rename = {
    'base': 'base',
    'visibility': 'visibility',
    'dt': 'datatime',
    'timezone': 'timezone',
    'id': 'city_id',
    'name': 'city_name',
    'code': 'code',
    'coord.lon': 'longitude',
    'coord.lat': 'latitude',
    'main.temp': 'temperature',
    'main.feels_like': 'feels_like',
    'main.temp_min': 'temp_min',
    'main.temp_max': 'temp_max',
    'main.pressure': 'pressure',
    'main.humidity': 'humidity',
    'main.sea_level': 'sea_level',
    'main.grnd_level': 'grnd_level',
    'wind.speed': 'wind_speed',
    'wind.deg': 'wind_deg',
    'wind.gust': 'wind_gust',
    'clouds.all': 'clouds_all',
    'sys.country': 'country',
    'sys.sunrise': 'sunrise',
    'sys.sunset': 'sunset'

}

columns_to_normalize = ['datatime', 'sunrise', 'sunset']


def create_dataframe(path_name: Path) -> pd.DataFrame | None:
    logging.info(f"Criando DataFrame a partir do arquivo: {path_name}")
  
    path = path_name.resolve()
    
    if not path.exists():
        logging.error(f"Arquivo não encontrado: {path}")
        return None
    
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)


    df = pd.json_normalize(data)
    logging.info(f"DataFrame criado com {len(df)} linhas e {len(df.columns)} colunas.")
    return df


def normalize_weather_data(df: pd.DataFrame) -> pd.DataFrame:

    logging.info("Normalizando os dados do DataFrame.")

    df_weather = pd.json_normalize(df['weather'].apply(lambda x: x[0]))

    df_weather = df_weather.rename(columns={
        'id': 'weather_id',
        'main': 'weather_main',
        'description': 'weather_description',
        'icon': 'weather_icon'
    })
    

    df = pd.concat([df.drop(columns=['weather']), df_weather], axis=1)
    logging.info(f"Coluna 'weather' normalizada - {len(df.columns)} colunas.")
    return df


def drop_unnecessary_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:

    
    logging.info(f"Removendo colunas desnecessárias: {columns_names}")
    df = df.drop(columns=columns_names, errors='ignore')
    logging.info(f"Colunas removidas. DataFrame agora tem {len(df.columns)} colunas.")
    return df


def rename_columns(df: pd.DataFrame, columns_rename: dict[str, str]) -> pd.DataFrame:

    logging.info(f"Renomeando colunas: {columns_rename}")
    df = df.rename(columns=columns_rename)
    logging.info("Colunas renomeadas com sucesso.")
    return df


def normalize_and_clean_data(df: pd.DataFrame, columns_names:list[str]) -> pd.DataFrame:

    logging.info("convertendo colunas para datetime {columns_names}")

    for name in columns_names:
        df[name] = pd.to_datetime(df[name], unit='s', errors='coerce', utc=True).dt.tz_convert('America/Sao_Paulo')

    logging.info("Colunas de data normalizadas para o fuso horário de São Paulo.")
    return df


def data_transformation_pipeline():
    print("\nIniciando pipeline de transformação de dados...\n")

    df = create_dataframe(path_name)
    if df is None:
        logging.error("Falha ao criar DataFrame. Encerrando pipeline.")
        return None
    df = normalize_weather_data(df)
    df = drop_unnecessary_columns(df, columns_names_to_drop)
    df = rename_columns(df, columns_name_to_rename)
    df = normalize_and_clean_data(df, columns_to_normalize)
    logging.info("Transformações concluidas...")
    
    return df