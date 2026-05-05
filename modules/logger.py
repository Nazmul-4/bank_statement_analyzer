# File: modules/logger.py

import logging
import os
from datetime import datetime
import config

def setup_logger(name):

    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    if not os.path.exists(config.LOGS_FOLDER):
        os.makedirs(config.LOGS_FOLDER)

    today        = datetime.now().strftime("%Y-%m-%d")
    log_filename = f"{config.LOGS_FOLDER}/app_{today}.log"

    file_handler = logging.FileHandler(log_filename, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger