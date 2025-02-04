import logging
from logging.handlers import RotatingFileHandler

# Настройка логирования
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# Консольный обработчик
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

# Обработчик для записи логов в файл с ротацией
file_handler = RotatingFileHandler("app/services/auth/auth.log", maxBytes=2000000, backupCount=5)
file_handler.setFormatter(formatter)

# Настройка логгера
logger = logging.getLogger("auth_logger")
logger.setLevel(logging.INFO)
logger.addHandler(console_handler)
logger.addHandler(file_handler)