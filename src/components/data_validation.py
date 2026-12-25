"""
Data validation component.

This module validates train and test datasets against the project schema,
detects dataset drift, writes a drift report, and saves validated datasets
to the configured data validation artifacts.
"""

import pandas as pd
import yaml
from dataclasses import dataclass
from pathlib import Path
from loguru import logger
from scipy.stats import ks_2samp

from components import DataIngestion
from config import DataValidationConfig


@dataclass(frozen=True)
class DataValidationArtifact:
    """
    Output paths produced by the data validation stage.
    """
    validation_status: bool
    valid_train_file_path: str
    valid_train_dataframe: pd.DataFrame
    valid_test_file_path: str
    valid_test_dataframe: pd.DataFrame
    invalid_train_file_path: str | None
    invalid_test_file_path: str | None
    drift_report_file_path: str | Path


class DataValidation:
    def __init__(self):
        self.data_ingestion = DataIngestion()
        self.data_ingestion_artifact = (
            self.data_ingestion.initiate_data_ingestion()
        )
        self.data_ingestion_config = self.data_ingestion.data_ingestion_config
        self.data_validation_config = DataValidationConfig()
        self.schema_file_path = self.data_validation_config.schema_file_path
        self.drift_report_file_path = (
            self.data_validation_config.drift_report_path
        )
        self. valid_train_file_path = (
            f'{self.data_validation_config.valid_data_dir}/'
            f'{self.data_ingestion_config.train_data_file_name}'
        )
        self. valid_test_file_path = (
            f'{self.data_validation_config.valid_data_dir}/'
            f'{self.data_ingestion_config.test_data_file_name}'
        )
        self.train_dataframe = self.data_ingestion_artifact.train_df
        self.test_dataframe = self.data_ingestion_artifact.test_df

    @logger.catch
    def _read_yaml_file(self, file_path: Path) -> dict:
        with open(file_path, 'rb') as yaml_file:
            return yaml.safe_load(yaml_file)

    def _validate_number_of_columns(
        self,
        schema_config: dict,
        dataframe: pd.DataFrame
    ) -> bool:
        number_of_columns = len(schema_config['columns'])
        number_of_dataframe_columns = len(dataframe.columns)
        logger.info(f'Required number of columns:{number_of_columns}')
        logger.info(f'Dataframe has columns:{number_of_dataframe_columns}')
        if number_of_dataframe_columns == number_of_columns:
            return True
        return False

    def validate_number_of_columns_for_train_test(
        self,
        schema_config: dict
    ) -> tuple[pd.DataFrame, bool, pd.DataFrame, bool]:
        train_status = self._validate_number_of_columns(
            schema_config, self.train_dataframe
        )
        test_status = self._validate_number_of_columns(
            schema_config, self.test_dataframe
        )
        return (
            self.train_dataframe,
            train_status,
            self.test_dataframe,
            test_status
        )

    def detect_dataset_drift(
        self, base_df, current_df, threshold=0.05
    ) -> tuple[Path, bool]:
        status = True
        report = {}
        for column in base_df.columns:
            d1 = base_df[column]
            d2 = current_df[column]
            sample_dist = ks_2samp(d1, d2)
            p_value = sample_dist.pvalue  # type: ignore[call-arg]
            if threshold <= p_value:
                is_found = False
            else:
                is_found = True
                status = False
            report.update(
                {
                    column: {
                        'p_value': float(p_value),
                        'drift_status': is_found
                    }
                }
            )

        self.drift_report_file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.drift_report_file_path, 'w') as file:
            yaml.dump(report, file)
        return self.drift_report_file_path, status

    def initiate_data_validation(self) -> DataValidationArtifact:
        schema_config = self._read_yaml_file(self.schema_file_path)

        # validate number of columns
        (
            train_dataframe,
            train_status,
            test_dataframe,
            test_status
        ) = self.validate_number_of_columns_for_train_test(schema_config)

        drift_report_file_path, drift_status = self.detect_dataset_drift(
            train_dataframe, test_dataframe
        )
        status = train_status and test_status and drift_status
        return DataValidationArtifact(
            validation_status=status,
            valid_train_file_path=self.valid_train_file_path,
            valid_train_dataframe=train_dataframe.copy(),
            valid_test_file_path=self.valid_test_file_path,
            valid_test_dataframe=test_dataframe.copy(),
            invalid_train_file_path=None,
            invalid_test_file_path=None,
            drift_report_file_path=drift_report_file_path
        )
