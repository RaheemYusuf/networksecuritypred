"""

"""

import pandas as pd
import yaml
from dataclasses import dataclass
from pathlib import Path
from loguru import logger
from sklearn.impute import KNNImputer
from sklearn.pipeline import Pipeline

from components import (
    DataIngestionArtifact, DataValidationArtifact
)
from config import (
    data_ingestion_config_settings,
    DataValidationConfigSettings,
    DataTransformationConfigSettings
)


@dataclass(frozen=True)
class DataTransformationArtifact:
    """
    Output paths produced by the data transformation stage.
    """
    transformed_object_file_path: str | Path
    transformed_train_file_path: str | Path
    transformed_test_file_path: str | Path
