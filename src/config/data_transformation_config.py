"""
Data transformation configuration settings.

This module loads the paths and file names used by the data transformation
component from the project environment configuration.
"""

from pathlib import Path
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


data_transformation_config_settings = (
    DataTransformationConfigSettings()  # type: ignore[call-arg]
)


class DataTransformationConfig:
    """
    Concrete paths used by the data transformation component.

    Attributes:
        transformed_data_dir (Path): Directory for transformed training and
            test NumPy arrays.
        transfromed_object_dir (Path): Directory for the serialized
            preprocessing object. The attribute name is retained for backward
            compatibility.
        target_column (str): Name of the target column excluded from features
            and appended to transformed arrays.
        imputer_params (dict): Parameters used to configure the KNN imputer.
        preprocess_object_file_path (Path): Complete path to the serialized
            preprocessing object.

    Methods:
        __init__: Constructor that initialises the DataTransformationConfig.
    """

    def __init__(self):
        _transformation_dir_name = (
            data_transformation_config_settings
            .data_transformation_dir_name
        )
        self.transformed_data_dir = Path(
            f'{_transformation_dir_name}/'
            f'{data_transformation_config_settings.transformed_data_dir}'
        )
        self.transfromed_object_dir = Path(
            f'{_transformation_dir_name}/'
            f'{data_transformation_config_settings.transformed_object_dir}'
        )
        self.target_column = (
            data_transformation_config_settings.target_column
        )
        self.imputer_params = (
            data_transformation_config_settings.imputer_param
        )
        _preprocess_object_file_name = (
            data_transformation_config_settings
            .preprocessing_object_file_name
        )
        self.preprocess_object_file_path = Path(
            f'{self.transfromed_object_dir}/'
            f'{_preprocess_object_file_name}'
        )
