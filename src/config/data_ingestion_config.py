"""
"""

from loguru import logger
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class DataIngestionSettings(BaseSettings):
    """
    """
    
    model_config = SettingsConfigDict(
        env_file='config/.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )
    
    data_ingestion_dir_name: str
    data_ingestion_feature_store_dir: str
    data_ingestion_ingested_dir: str
    data_file_name: str
    train_data_file_name: str
    test_data_file_name: str
    train_test_split_ratio: float
    

data_ingestion_config_settings = DataIngestionSettings() # type: ignore[call-arg]