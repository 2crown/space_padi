from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Space Padi"

    class Config:
        env_file = ".env"