"""Configuração de logs estruturados com Loguru (console + arquivo com rotação)."""
import sys

from loguru import logger

LOG_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | "
    "<cyan>{name}</cyan> - <level>{message}</level>"
)


def configurar_logs() -> None:
    logger.remove()
    logger.add(sys.stdout, format=LOG_FORMAT, level="INFO")
    # Arquivo em JSON (serialize=True) facilita ingestão futura por Loki/ELK
    logger.add("logs/api.log", level="INFO", rotation="10 MB", retention="7 days", serialize=True)
