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
