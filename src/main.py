"""Process entry: settings, logging, then uvicorn with the app factory."""

import uvicorn
from dotenv import load_dotenv

from src.configs.app_settings import AppSettings
from src.logging.setup_logging import setup_logging


def main() -> None:
    load_dotenv()
    settings = AppSettings.get_instance()
    setup_logging(settings)
    uvicorn.run(
        "src.app:create_app",
        factory=True,
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
