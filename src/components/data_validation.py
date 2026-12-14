"""

"""

import pandas as pd
import yaml
from dataclasses import dataclass
from pathlib import Path
from loguru import logger
from scipy.stats import ks_2samp

from components import dataingestion
from config import data_validation_config_settings


@dataclass(frozen=True)
class DataValidationArtifact:
    """
    Output paths produced by the data ingestion stage.
    """
    validation_status: bool
    valid_train_file_path: str
    valid_test_file_path: str
    invalid_train_file_path: str
    invalid_test_file_path: str
    drift_report_file_path: str 
    
    
class DataValidation:
    def __init__(self, data_ingestion_artifact:DataIngestionArtifact,
                 data_validation_config:DataValidationConfigSettings):
        
        try:
            self.data_ingestion_artifact = data_ingestion.initiate_dataingestion()
            self_schema_config = read_yaml_file(
                data_validation_config_settings.schema_file_path
            )
        except Exception as exc:
            logger.exception(f'{exc}')
            raise
    
    def _read_yaml_file(file_path: Path) -> dict:
        try:
            with open(file_path, 'rb') as yaml_file:
                return yaml.safe_load(yaml_file)
        except Exception as e:
            logger.exception(f'{e}')
            raise