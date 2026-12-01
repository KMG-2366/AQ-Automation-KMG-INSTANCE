import logging
import re
from datetime import datetime
from functools import wraps
from pathlib import Path

from utilities.config import Config

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIRECTORY = PROJECT_ROOT / "artifacts" / "logs"

LOGGER_NAME = "aq_automation"


def get_logger():

    return logging.getLogger(LOGGER_NAME)


def safe_name(value):

    return re.sub(r"[^a-zA-Z0-9_.-]+", "_", str(value)).strip("._") or "test"


def module_name_for(item):

    module_name = Path(str(item.path)).stem

    if module_name.startswith("test_"):
        module_name = module_name[5:]

    return safe_name(module_name)


def configure_test_logger(item):

    logger = get_logger()

    # Close previous handlers before configuring a new attempt
    for handler in list(logger.handlers):
        logger.removeHandler(handler)

        handler.flush()
        handler.close()

    module_name = module_name_for(item)

    attempt = getattr(item, "execution_count", 1)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    module_directory = LOG_DIRECTORY / module_name

    module_directory.mkdir(parents=True, exist_ok=True)

    log_file = module_directory / (f"{safe_name(item.name)}_attempt_{attempt}_{timestamp}.log")

    logger.setLevel(logging.INFO)
    logger.propagate = False

    file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)

    item._aq_log_file = log_file

    logger.info("TEST EXECUTION STARTED")
    logger.info("Test: %s", item.nodeid)
    logger.info("Attempt: %s", attempt)

    return logger


def close_test_logger():

    logger = get_logger()

    for handler in list(logger.handlers):
        handler.flush()

        logger.removeHandler(handler)

        handler.close()


def redact_secrets(message):

    message = str(message)

    secrets = [Config.AQ_USERNAME, Config.AQ_PASSWORD]

    for secret in secrets:
        if isinstance(secret, str) and secret:
            message = message.replace(secret, "[REDACTED]")

    return message


# ============================================================
# AUTOMATIC POM METHOD LOGGING
# ============================================================


def log_page_action(method):

    @wraps(method)
    def wrapper(self, *args, **kwargs):

        logger = get_logger()

        page_class = self.__class__.__name__

        action_name = method.__name__

        logger.info("POM ACTION STARTED | %s.%s", page_class, action_name)

        try:
            result = method(self, *args, **kwargs)

        except Exception as exc:
            # Never log method arguments or credential values
            logger.error(
                "POM ACTION FAILED | %s.%s | %s",
                page_class,
                action_name,
                type(exc).__name__,
            )

            raise

        logger.info("POM ACTION COMPLETED | %s.%s", page_class, action_name)

        return result

    wrapper._aq_auto_logged = True

    return wrapper
