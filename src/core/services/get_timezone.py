from timezonefinder import TimezoneFinder
from zoneinfo import ZoneInfo, available_timezones
from core.middlewares import logger


async def get_timezone_by_coordinates(
        latitude: float,
        longitude: float,
) -> str:
    """
    Time zone determination by coordinates (offline)
    """
    try:
        tf = TimezoneFinder()
        timezone_name = tf.timezone_at(lat=latitude, lng=longitude)

        if timezone_name and timezone_name in available_timezones():
            return timezone_name
        else:
            return "UTC"

    except Exception as e:
        logger.error(f"Error getting timezone from coordinates: {e}")
        return "UTC"
