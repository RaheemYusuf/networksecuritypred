from components import DataIngestion
from config import db, db_settings
from loguru import logger


@logger.catch
def main():
    DataIngestion().initiate_data_ingestion()


if __name__ == '__main__':
    main()
