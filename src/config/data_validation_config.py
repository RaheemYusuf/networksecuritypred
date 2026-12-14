"""
"""

from loguru import logger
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
    data_validation_valid_dir: str
    data_validation_invalid_dir: str
    data_validation_drift_report_dir: str
    data_validation_drift_report_file_name: str
    schema_file_path: Path
    

data_validation_config_settings = DataValidationConfigSettings() # type: ignore[call-arg]