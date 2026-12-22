"""

"""

import numpy as np
import pickle
from dataclasses import dataclass
from pathlib import Path
from loguru import logger
from sklearn.impute import KNNImputer
from sklearn.pipeline import Pipeline

from components import (
    DataValidationArtifact
)
from config import (
    DataIngestionConfigSettings,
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


class DataTransformation:
    def __init__(
        self,
        data_validation_artifact: DataValidationArtifact,
        data_ingestion_config: DataIngestionConfigSettings,
        data_validation_config: DataValidationConfigSettings,
        data_transformation_config: DataTransformationConfigSettings
    ):
        self.data_validation_artifact = data_validation_artifact
        self.data_ingestion_config = data_ingestion_config
        self.data_validation_config = data_validation_config
        self.data_transformation_config = data_transformation_config
        self.target_column = data_transformation_config.target_column
        self.imputer_params = data_transformation_config.imputer_param
        transformation_dir = (
            f'{self.data_transformation_config.data_transformation_dir_name}/'
            f'{self.data_transformation_config.transformed_data_dir}'
        )
        transformed_object_dir = (
            f'{self.data_transformation_config.data_transformation_dir_name}/'
            f'{self.data_transformation_config.transformed_object_dir}'
        )
        train_file_name = (
            self.data_ingestion_config.train_data_file_name.replace(
                'parquet', 'npy'
            )
        )
        test_file_name = (
            self.data_ingestion_config.test_data_file_name.replace(
                'parquet', 'npy'
            )
        )
        object_file_name = (
            self.data_transformation_config.preprocessing_object_file_name
        )
        self.transformed_train_file_path = Path(
            f'{transformation_dir}/{train_file_name}'
        )
        self.transformed_test_file_path = Path(
            f'{transformation_dir}/{test_file_name}'
        )
        self.transformed_object_file_path = Path(
            f'{transformed_object_dir}/'
            f'{object_file_name}'
        )

    def get_data_transformer_object(self) -> Pipeline:
        """
        It initialises a KNNImputer object with the parameters specified in the
        data transformation config and returns a Pipeline object with the
        KNNImputer object as the first step.

        Args:
            cls: DataTransformation.

        Returns:
            A pipeline object.
        """
        logger.info(
            'Entered get_data_transformer_object '
            'method of Transformation class.'
        )
        imputer = KNNImputer(**self.imputer_params)
        logger.info(
            f'Initialise KNNImputer with {self.imputer_params}'
        )
        processor = Pipeline([('imputer', imputer)])
        return processor

    def save_numpy_array_data(self, file_path: str | Path, array: np.ndarray):
        """
        Save numpy array data to file

        Args:
            file_path (str): location of file to save
            array (np.array): np.array data to save
        """
        dir_path = Path(file_path)
        dir_path.parent.mkdir(parents=True, exist_ok=True)

        with open(dir_path, 'wb') as file_obj:
            np.save(file_obj, array)

    def save_object(self, file_path: Path, obj: object) -> None:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'wb') as file_obj:
            pickle.dump(obj, file_obj)
        logger.info(
            'Exited the save_object method of DataTransformation.'
        )

    def initiate_data_transformation(self) -> DataTransformationArtifact:
        logger.info('Entered initiate_data_transformation '
                    'method of DataTransformation class.'
                    )
        logger.info('Starting data transformation...')
        train_df = self.data_validation_artifact.valid_train_dataframe
        test_df = self.data_validation_artifact.valid_test_dataframe

        # training dataframe
        input_feature_train_df = train_df.drop(
            columns=[self.target_column]
        )
        target_feature_train_df = train_df[self.target_column]
        target_feature_train_df = target_feature_train_df.replace(-1, 0)

        # testing dataframe
        input_feature_test_df = test_df.drop(
            columns=[self.target_column]
        )
        target_feature_test_df = test_df[self.target_column]
        target_feature_test_df = target_feature_test_df.replace(-1, 0)

        # data_transformer
        preprocessor = self.get_data_transformer_object()
        preprocessor_object = preprocessor.fit(input_feature_train_df)
        transformed_input_train_feature = (
            preprocessor_object.transform(input_feature_train_df)
        )
        transformed_input_test_feature = (
            preprocessor_object.transform(input_feature_test_df)
        )

        train_arr = np.c_[
            transformed_input_train_feature,
            np.array(target_feature_train_df)
        ]
        test_arr = np.c_[
            transformed_input_test_feature,
            np.array(target_feature_test_df)
        ]

        # Save numpy array data
        self.save_numpy_array_data(
            self.transformed_train_file_path,
            array=train_arr,
        )
        self.save_numpy_array_data(
            self.transformed_test_file_path,
            test_arr,
        )
        self.save_object(
            self.transformed_object_file_path,
            preprocessor_object,
        )

        # Preparing artifacts
        return DataTransformationArtifact(
            transformed_object_file_path=self.transformed_object_file_path,
            transformed_train_file_path=self.transformed_train_file_path,
            transformed_test_file_path=self.transformed_test_file_path
        )
