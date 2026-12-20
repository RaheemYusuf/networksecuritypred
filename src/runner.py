from config import DataIngestionConfigSettings, DataValidationConfigSettings
from components import (
    DataIngestion,
    DataValidation
)
from loguru import logger


@logger.catch
def main():
    data_ingestion = DataIngestion(
        data_ingestion_config_settings=(
            DataIngestionConfigSettings()  # type: ignore[call-arg]
        )
    )

    data_ingestion_artifact = data_ingestion.initiate_data_ingestion()

    data_validation = DataValidation(
        data_ingestion_artifact=data_ingestion_artifact,
        data_ingestion_config=(
            DataIngestionConfigSettings()  # type: ignore[call-arg]
        ),
        data_validation_config=(
            DataValidationConfigSettings()  # type: ignore[call-arg]
        )
    )
    data_validation.initiate_data_validation()


if __name__ == '__main__':
    main()
