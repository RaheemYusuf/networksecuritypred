"""
Model Trainer configuration settings.

This module loads the paths,file names and threshold used by the data
model trainer component from the project environment configuration.
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class ModelTrainerConfigSettings(BaseSettings):
    """
    Environment-backed settings for the model trainer component.

    Attributes:
        model_config (SettingsConfigDict):
            Pydantic settings configuration that loads environment values from
            src/config/.env and ignores unrelated variables.
        model_trainer_dir_name (str):
            Root directory for model trainer artifacts.
        trained_model_dir (str):
            Directory beneath the trainer root where the trained model is
            stored.
        trained_model_name (str):
            File name of the serialized trained model.
        expected_score (float):
            Minimum acceptable model score.
        over_under_fitting_threshold (float):
            Maximum acceptable performance difference used to identify
            overfitting or underfitting.
    """

    model_config = SettingsConfigDict(
        env_file='config/.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    model_trainer_dir_name: str
    trained_model_dir: str
    trained_model_name: str
    expected_score: float
    over_under_fitting_threshold: float


model_trainer_config_settings = (
    ModelTrainerConfigSettings()  # type: ignore[call-arg]
)


class ModelTrainerConfig:
    """
    Concrete paths and thresholds used by the model trainer component.

    Attributes:
        trained_model_path (Path):
            Full path where the serialized trained model is stored. It combines
            the model trainer directory, trained-model directory, and model
            file name.
        expected_accuracy (float):
            Minimum acceptable model score from the environment configuration.
            Models that score below this value should not be considered
            acceptable.
        overfitting_underfitting_threshold (float):
            Maximum acceptable difference used to detect overfitting or
            underfitting between model performance metrics.

    Methods:
        __init__: Constructor that initialises the ModelTrainerConfig.
    """

    def __init__(self):
        self.trained_model_path = Path(
            f'{model_trainer_config_settings.model_trainer_dir_name}/'
            f'{model_trainer_config_settings.trained_model_dir}/'
            f'{model_trainer_config_settings.trained_model_name}'
        )
        self.expected_accuracy = model_trainer_config_settings.expected_score
        self.overfitting_underfitting_threshold = (
            model_trainer_config_settings.over_under_fitting_threshold
        )
