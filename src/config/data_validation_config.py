"""
Data validation configuration settings.

This module loads the paths and file names used by the data validation
component from the project environment configuration.
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class DataValidationConfigSettings(BaseSettings):
    """
    Data validation configuration settings.

    Attributes:
    model_config (SettingsConfigDict): Model config, loaded from .env file.
    data_validation_dir_name (str): data validation directory name.
    valid_dir (str): valid data directory.
    invalid_dir (str): invalid data directory.
    drift_report_dir (str): drift report directory.
    drift_report_file_name (str): drift report file name.
    schema_file_path (str): the file path for the schema file.
    """

    model_config = SettingsConfigDict(
        env_file='config/.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    data_validation_dir_name: str
    valid_dir: str
    invalid_dir: str
    drift_report_dir: str
    drift_report_file_name: str
    schema_file_path: Path


data_validation_config_settings = (
    DataValidationConfigSettings()  # type: ignore[call-arg]
)


class DataValidationConfig:
    """
    Concrete paths used by the data validation component.

    Attributes:
        valid_data_dir (Path): Directory where train and test datasets that
            pass data validation are stored.
        invalid_data_dir (Path): Directory reserved for train or test datasets
            that fail data validation.
        drift_report_path (Path): Complete path to the YAML report that
            records dataset drift results.
        schema_file_path (Path): Path to the YAML schema containing the
            expected column structure for validation.

    Methods:
        __init__: Constructor that initialises the DataValidationConfig.
    """

    def __init__(self):
        self.valid_data_dir = Path(
            f'{data_validation_config_settings.data_validation_dir_name}/'
            f'{data_validation_config_settings.valid_dir}'
        )
        self.invalid_data_dir = Path(
            f'{data_validation_config_settings.data_validation_dir_name}/'
            f'{data_validation_config_settings.invalid_dir}'
        )
        self.drift_report_path = Path(
            f'{data_validation_config_settings.data_validation_dir_name}/'
            f'{data_validation_config_settings.drift_report_dir}/'
            f'{data_validation_config_settings.drift_report_file_name}'
        )
        self.schema_file_path = (
            data_validation_config_settings.schema_file_path
        )
