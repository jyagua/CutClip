from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    gemini_api_key: str = ""
    autocut_base_url: str = "http://localhost:8080"
    download_dir: str = "downloads"
    clips_dir: str = "clips"
    gemini_model: str = "gemini-2.5-flash"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
Path(settings.download_dir).mkdir(exist_ok=True)
Path(settings.clips_dir).mkdir(exist_ok=True)
