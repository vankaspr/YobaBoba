from pathlib import Path
import aiofiles

from core.middlewares import logger


def get_log_file_path() -> Path:
    """Returns the correct log file path for both local and Docker environments"""
    # Пробуем несколько возможных путей
    possible_paths = [
        Path("/app/data/logs/bot.log"),  # Docker путь
        Path("data/logs/bot.log"),  # Локальный путь
        Path(__file__).parent.parent.parent / "data" / "logs" / "bot.log"  # Relative from src
    ]

    for path in possible_paths:
        if path.exists():
            return path

    # Если файл не найден, возвращаем путь по умолчанию для Docker
    return Path("/app/data/logs/bot.log")


def get_filtered_logs(logs: list[str]) -> list[str]:
    """Returns only logs with levels ERROR, WARNING or DEBUG."""
    filtered_logs = []
    level_logs = ["ERROR", "WARNING", "DEBUG"]

    for line in logs:
        if any(level in line for level in level_logs):
            filtered_logs.append(line)

    return filtered_logs


async def read_log_file(file_path: Path) -> list[str]:
    """Reads log file"""
    try:
        if not file_path.exists():
            logger.error(f"Log file not found: {file_path}")
            file_path.parent.mkdir(parents=True, exist_ok=True)
            async with aiofiles.open(file_path, "w") as f:
                await f.write("")
            return []

        async with aiofiles.open(file_path, "r", encoding="utf-8") as f:
            logs = await f.readlines()
            return logs

    except Exception as e:
        logger.error(f"Error reading log file: {e}")
        return []


def get_last_filtered_line(logs: list[str], count: int = 10) -> str | None:
    """Return last 10 filtered line in log file"""
    filtered = get_filtered_logs(logs)
    if not filtered:
        logger.debug("Логи не найдены, возможно проблема с путём до файла")
        return "Логи не найдены"
    return "".join(filtered[-count:])


async def get_error_logs() -> str:
    """Main point to get error logs"""
    log_file = get_log_file_path()
    logger.debug(f"Reading logs from: {log_file}")
    logs = await read_log_file(log_file)
    return get_last_filtered_line(logs)
