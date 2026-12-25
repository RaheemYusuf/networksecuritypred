"""
Data ingestion configuration settings.

This module loads the paths and file names used by the data ingestion
component from the project environment configuration.
"""

from pathlib import Path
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
    feature_store_dir: str
    ingested_dir: str
    data_file_name: str
    train_data_file_name: str
    test_data_file_name: str
    train_test_split_ratio: float


data_ingestion_config_settings = (
    DataIngestionConfigSettings()  # type: ignore[call-arg]
)


class DataIngestionConfig:
    """
    Concrete paths used by the data ingestion component.

    Attributes:
        data_ingestion_dir (Path): Directory containing the ingested data files.
        raw_data_path (Path): Path to the raw collection data saved as Parquet.
        train_data_file_name (str): File name for the training dataset.
        training_file_path (Path): Path to the split training dataset.
        test_data_file_name (str): File name for the testing dataset.
        testing_file_path (Path): Path to the split testing dataset.
        train_test_split_ratio (float): Fraction of data reserved for testing.

    Methods:
        __init__: Constructor that initialises the DataIngestionConfig.
    """

    def __init__(self):
        self.data_ingestion_dir = Path(
            f'{data_ingestion_config_settings.data_ingestion_dir_name}/'
            f'{data_ingestion_config_settings.ingested_dir}'
        )
        self.raw_data_path = Path(
            f'{self.data_ingestion_dir}/'
            f'{data_ingestion_config_settings.data_file_name}'
        )
        self.train_data_file_name = (
            data_ingestion_config_settings.train_data_file_name
        )
        self.training_file_path = Path(
            f'{self.data_ingestion_dir}/'
            f'{self.train_data_file_name}'
        )
        self.test_data_file_name = (
            data_ingestion_config_settings.test_data_file_name
        )
        self.testing_file_path = Path(
            f'{self.data_ingestion_dir}/'
            f'{self.test_data_file_name}'
        )
        self.train_test_split_ratio = (
            data_ingestion_config_settings.train_test_split_ratio
        )
