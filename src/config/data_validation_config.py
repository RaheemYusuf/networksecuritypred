"""
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class DataValidationConfigSettings(BaseSettings):
    """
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
