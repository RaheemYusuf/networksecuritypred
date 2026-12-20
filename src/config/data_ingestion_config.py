"""
Data ingestion configuration settings.

This module loads the paths and file names used by the data ingestion
component from the project environment configuration.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class DataIngestionConfigSettings(BaseSettings):
    """
    Data ingestion configuration settings.

        Attributes:
        model_config (SettingsConfigDict): Model config, loaded from .env file.
        data_ingestion_dir_name (str): data ingestion directory name.
        data_ingestion_feature_store_dir (str): feature store directory.
        data_ingestion_ingested_dir (str): ingested data directory.
        data_file_name (str): name of the data file ingested.
        train_data_file_name (str): name of train data file.
        test_data_file_name (str): name of test data file.
        train_test_split_ratio (float): test split ratio.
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
