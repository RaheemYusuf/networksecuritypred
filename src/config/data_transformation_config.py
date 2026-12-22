"""
Data transformation configuration settings.

This module loads the paths and file names used by the data transformation
component from the project environment configuration.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class DataTransformationConfigSettings(BaseSettings):
    """
    Data ingestion configuration settings.

    Attributes:
        model_config (SettingsConfigDict): Model config, loaded from .env file.
        data_transformation_dir_name (str): data transformation directory name.
        transformed_data_dir (str): transformed directory.
        transformed_object_dir (str): transformed object directory.
        target_column (str): the target column for the project.
        imputer_param (dict): information needed for transforming the data.
    """

    model_config = SettingsConfigDict(
        env_file='config/.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    data_transformation_dir_name: str
    transformed_data_dir: str
    transformed_object_dir: str
    target_column: str
    imputer_param: dict
    preprocessing_object_file_name: str
