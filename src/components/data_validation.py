"""

"""

import pandas as pd
import yaml
from dataclasses import dataclass
from pathlib import Path
from loguru import logger
from scipy.stats import ks_2samp

from components import DataIngestionArtifact
from config import (DataIngestionConfigSettings,
                    DataValidationConfigSettings
                    )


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
    def __init__(self, data_ingestion_artifact: DataIngestionArtifact,
                 data_ingestion_config: DataIngestionConfigSettings,
                 data_validation_config: DataValidationConfigSettings):

        try:
            self.data_ingestion_artifact = data_ingestion_artifact
            self.data_ingestion_config = data_ingestion_config
            self.data_validation_config = data_validation_config
            self._schema_config = self._read_yaml_file(
                data_validation_config.schema_file_path
            )
        except Exception as exc:
            logger.exception(f'{exc}')
            raise

    def _read_yaml_file(self, file_path: Path) -> dict:
        try:
            with open(file_path, 'rb') as yaml_file:
                return yaml.safe_load(yaml_file)
        except Exception as e:
            logger.exception(f'{e}')
            raise

    def validate_number_of_columns(self, dataframe: pd.DataFrame) -> bool:
        try:
            number_of_columns = len(self._schema_config['columns'])
            number_of_dataframe_columns = len(dataframe.columns)
            logger.info(f'Required number of columns:{number_of_columns}')
            logger.info(f'Dataframe has columns:{number_of_dataframe_columns}')
            if number_of_dataframe_columns == number_of_columns:
                return True
            return False
        except Exception as e:
            logger.exception(f'{e}')
            raise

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
        drift_report_file_path = Path(
            f'{self.data_validation_config.data_validation_dir_name}/'
            f'{self.data_validation_config.drift_report_dir}/'
            f'{self.data_validation_config.drift_report_file_name}'
        )

        drift_report_file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(drift_report_file_path, 'w') as file:
            yaml.dump(report, file)
        return drift_report_file_path, status

    def initiate_data_validation(self) -> DataValidationArtifact:
        train_dataframe = self.data_ingestion_artifact.train_df
        test_dataframe = self.data_ingestion_artifact.test_df

        # validate number of columns
        train_status = self.validate_number_of_columns(train_dataframe)
        test_status = self.validate_number_of_columns(test_dataframe)

        drift_report_file_path, drift_status = self.detect_dataset_drift(
            train_dataframe, test_dataframe
        )
        status = train_status and test_status and drift_status
        valid_train_file_path = (
            f'{self.data_validation_config.data_validation_dir_name}/'
            f'{self.data_validation_config.valid_dir}/'
            f'{self.data_ingestion_config.train_data_file_name}'
        )
        valid_test_file_path = (
            f'{self.data_validation_config.data_validation_dir_name}/'
            f'{self.data_validation_config.valid_dir}/'
            f'{self.data_ingestion_config.test_data_file_name}'
        )
        dataframes = [train_dataframe, test_dataframe]
        paths = [valid_train_file_path, valid_test_file_path]

        for dataframe, path in zip(dataframes, paths, strict=True):
            path = Path(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            dataframe.to_parquet(
                path, engine='pyarrow', compression='snappy'
            )
        return DataValidationArtifact(
            validation_status=status,
            valid_train_file_path=valid_train_file_path,
            valid_train_dataframe=train_dataframe,
            valid_test_file_path=valid_test_file_path,
            valid_test_dataframe=test_dataframe,
            invalid_train_file_path=None,
            invalid_test_file_path=None,
            drift_report_file_path=drift_report_file_path
        )
