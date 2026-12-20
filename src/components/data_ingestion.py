"""
This module extracts data from MongoDB, saves raw and split datasets
as Parquet files in the feature store, and interfaces with DuckDB.

It includes functions to:
- export data collection from MongoDB and save as parquet.
- split the saved data into train and test data.
- save the splitted data into a database.
"""

import pandas as pd
from dataclasses import dataclass
from pathlib import Path
from loguru import logger
from sklearn.model_selection import train_test_split

from config import (
    DataIngestionConfigSettings,
    mongodb_init,
    mongodb_settings,
)


@dataclass(frozen=True)
class DataIngestionArtifact:
    """
    Output paths produced by the data ingestion stage.
    """
    raw_file_path: Path
    train_df: pd.DataFrame
    test_df: pd.DataFrame
    train_file_path: Path
    test_file_path: Path


class DataIngestion:
    """
    Data ingestion setup for the application.
    Handles extraction from MongoDB, Parquet storage, and train/test splitting.

    Attributes:
        db_name: MongoDB database name.
        collection_name: MongoDB collection name.

    Methods:
        __init__: Constructor that initialises the DataIngestion.
        _export_collection_as_parquet: This export MongoDB collection and
            and save it as a parquet
        _fetch_collection_as_dataframe: This fetch the data from MongoDB and
            save as DataFrame.
        _split_data_as_train_test: Splits the data into train and test data.
        _save_feature_to_db: Saves the splitted data into a database.
        initiate_data_ingestion: This initiate the data ingestion.
    """
    def __init__(self,
                 data_ingestion_config_settings: DataIngestionConfigSettings
                 ) -> None:
        self.raw_data_path = Path(
            f'{data_ingestion_config_settings.data_ingestion_dir_name}/'
            f'{data_ingestion_config_settings.data_file_name}'
        )
        self.train_data_path = Path(
            f'{data_ingestion_config_settings.data_ingestion_dir_name}/'
            f'{data_ingestion_config_settings.train_data_file_name}'
        )
        self.test_data_path = Path(
            f'{data_ingestion_config_settings.data_ingestion_dir_name}/'
            f'{data_ingestion_config_settings.test_data_file_name}'
        )
        self.test_size = data_ingestion_config_settings.train_test_split_ratio

    def _fetch_collection_as_dataframe(self) -> tuple[pd.DataFrame, Path]:
        """
        Fetches all records from MongoDB and returns them as a DataFrame.
        """
        # 1. MongoDB connection
        db_name = mongodb_settings.mongodb_database_name
        collection_name = mongodb_settings.mongodb_collection_name
        mongodb_client = mongodb_init.init_mongodb_client()

        try:
            logger.info(
                f'Fecthing records from {db_name}.{collection_name}...'
            )
            collection = mongodb_client[db_name][collection_name]
            cursor = collection.find(
                {}, {"_id": 0}
            )  # Exclude _id to prevent typing error
            # 2. Load data entirely into a Pandas DataFrame
            dataframe = pd.DataFrame(list(cursor))

            if dataframe.empty:
                raise ValueError(
                    f"Collection '{db_name}.{collection_name}'"
                    "returned 0 records"
                )

            self.raw_data_path.parent.mkdir(parents=True, exist_ok=True)
            dataframe.to_parquet(
                self.raw_data_path, engine='pyarrow', compression='snappy'
            )
            logger.info(
                f'dataframe saved as parquet file,'
                f'filepath is {self.raw_data_path}. '
                f'Dataframe contains {len(dataframe)} rows.'
            )
            return dataframe, self.raw_data_path
        finally:
            mongodb_client.close()

    def _split_data_as_train_test(
        self, dataframe: pd.DataFrame,
    ) -> tuple[pd.DataFrame, pd.DataFrame, Path, Path]:
        """
        Splits the dataset deterministically and saves
        train/test Parquet files.
        """
        train_set, test_set = train_test_split(
            dataframe,
            test_size=self.test_size,
            random_state=42,
        )
        logger.info(
            f'Split datset into train ({len(train_set)} rows)'
            f'and test ({len(test_set)} rows).'
            f'total rows {len(train_set)+len(test_set)}'
        )

        dataframes = [train_set, test_set]
        paths = [self.train_data_path, self.test_data_path]

        for dataframe, path in zip(dataframes, paths, strict=True):
            path.parent.mkdir(parents=True, exist_ok=True)
            dataframe.to_parquet(
                path, engine='pyarrow', compression='snappy'
            )
        return train_set, test_set, self.train_data_path, self.test_data_path

    def initiate_data_ingestion(self) -> DataIngestionArtifact:
        """
        Orchestrates the full data ingestion workflow.
        """
        try:
            logger.info('Starting data ingestion...')
            dataframe, raw_path = self._fetch_collection_as_dataframe()
            train_set, test_set, train_path, test_path = (
                self._split_data_as_train_test(dataframe)
            )

            logger.info('Data ingestion completed successfully.')
            return DataIngestionArtifact(
                raw_file_path=raw_path,
                train_df=train_set,
                test_df=test_set,
                train_file_path=train_path,
                test_file_path=test_path,
            )
        except Exception as exc:
            logger.exception(f'Data ingestion failed: {exc}')
            raise
