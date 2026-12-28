"""Application configuration and shared constants."""

import os
from dataclasses import dataclass
from typing import Optional, Tuple

APP_DIR_NAME = "pdf-unlocker"
SUPPORTED_LANGUAGES: Tuple[str, ...] = ("en", "ru")


@dataclass
class AppConfig:
    """Application configuration shared by the UI and the processing core."""

    name: str = "PDF Unlocker"
    version: str = "0.1.0"
    settings_dir_name: str = APP_DIR_NAME
    supported_languages: Tuple[str, ...] = SUPPORTED_LANGUAGES
    default_check_updates: bool = True
    output_dir_name: str = "processed_pdf"
    window_width: int = 980
    window_height: int = 640
    update_check_startup_delay_ms: int = 1500

    def default_output_directory(self, home: Optional[str] = None) -> str:
        """Default output folder: ``processed_pdf`` on the user's Desktop.

        Falls back to the home directory when there is no Desktop folder, so
        the default is never an unwritable install directory.
        """
        user_home = os.path.expanduser("~") if home is None else home
        desktop = os.path.join(user_home, "Desktop")
        base = desktop if os.path.isdir(desktop) else user_home
        return os.path.join(base, self.output_dir_name)


config = AppConfig()
