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
    DataIngestionConfig,
    mongodb_init,
    mongodb_settings,
)


@dataclass(frozen=True)
class DataIngestionArtifact:
    """
    Output paths produced by the data ingestion stage.
    """
    main_df: pd.DataFrame
    train_df: pd.DataFrame
    test_df: pd.DataFrame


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
    def __init__(self) -> None:
        self.data_ingestion_config = DataIngestionConfig()
        self.raw_data_path = self.data_ingestion_config.raw_data_path
        self.train_data_path = self.data_ingestion_config.training_file_path
        self.test_data_path = self.data_ingestion_config.testing_file_path
        self.test_size = self.data_ingestion_config.train_test_split_ratio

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

    @logger.catch
    def initiate_data_ingestion(self) -> DataIngestionArtifact:
        """
        Orchestrates the full data ingestion workflow.
        """
        logger.info('Starting data ingestion...')
        dataframe, _ = self._fetch_collection_as_dataframe()
        train_set, test_set, _, _ = (
            self._split_data_as_train_test(dataframe)
        )

        logger.info('Data ingestion completed successfully.')
        return DataIngestionArtifact(
            main_df=dataframe,
            train_df=train_set,
            test_df=test_set,
        )
