from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    app_name: str = "CampusMate 校园生活百事通助手"
    school_name: str = "安徽交通职业技术学院"
    academic_term_start: str = "2025-09-01"
    llm_provider: str = "spark"
    spark_api_password: str = ""
    spark_base_url: str = "https://spark-api-open.xf-yun.com/x2/"
    spark_model: str = "spark-x"
    spark_thinking: str = "disabled"
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    admin_username: str = "admin"
    admin_password: str = "admin"
    admin_session_token: str = "campusmate-local-admin"

    model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".env"), extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
