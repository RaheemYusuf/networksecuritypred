from components import (
    DataIngestion,
    DataValidation,
    DataTransformation
)
from loguru import logger


@logger.catch(reraise=True)
def main():
    logger.info('Data ingestion stage started.')
    data_ingestion = DataIngestion()
    data_ingestion.initiate_data_ingestion()
    logger.info('Data ingestion stage ended.')

    logger.info('Data validation stage started.')
    data_validation = DataValidation()
    data_validation.initiate_data_validation()
    logger.info('Data validation ended.')

    logger.info('Data transformation started.')
    data_transformation = DataTransformation()
    data_transformation.initiate_data_transformation()
    logger.info('Data transformation ended.')


if __name__ == '__main__':
    main()
