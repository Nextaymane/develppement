import logging
from logging.handlers import RotatingFileHandler
from typing import Optional

class Logger:
    """
    A utility class for setting up and using a logger with rotating file handler.
    """

    def __init__(self, name: str, log_file: str, level: int = logging.INFO, max_bytes: int = 10**6, backup_count: int = 5):
        """
        Initializes the logger with a rotating file handler.

        :param name: Name of the logger.
        :param log_file: File path for the log file.
        :param level: Logging level.
        :param max_bytes: Maximum size of the log file in bytes before rotation.
        :param backup_count: Number of backup files to keep.
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        self.logger.propagate = False

        # Create a rotating file handler
        handler = RotatingFileHandler(log_file, maxBytes=max_bytes, backupCount=backup_count)
        handler.setLevel(level)

        # Create a console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)

        # Create a logging format
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        # Add the handlers to the logger
        self.logger.addHandler(handler)
        self.logger.addHandler(console_handler)

    def get_logger(self) -> logging.Logger:
        """
        Returns the logger instance.

        :return: Configured logger instance.
        """
        return self.logger

def setup_logging(name: str, log_file: str, level: Optional[int] = logging.INFO) -> logging.Logger:
    """
    Sets up and returns a logger with the specified configuration.

    :param name: Name of the logger.
    :param log_file: File path for the log file.
    :param level: Logging level.
    :return: Configured logger instance.
    """
    logger_util = Logger(name, log_file, level)
    return logger_util.get_logger()

# Example usage
if __name__ == "__main__":
    logger = setup_logging('my_app', 'app.log')
    logger.info('This is an info message')
    logger.error('This is an error message')