import os
from pydantic import BaseSettings, Field, ValidationError

class Settings(BaseSettings):
    # Application settings
    APP_NAME: str = Field("AGENT-4", env="APP_NAME")
    DEBUG: bool = Field(False, env="DEBUG")

    # Database settings
    DATABASE_URL: str = Field(..., env="DATABASE_URL")

    # JWT settings
    JWT_SECRET_KEY: str = Field(..., env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field("HS256", env="JWT_ALGORITHM")
    JWT_EXPIRATION_DELTA: int = Field(3600, env="JWT_EXPIRATION_DELTA")  # in seconds

    # OAuth2 settings
    OAUTH2_CLIENT_ID: str = Field(..., env="OAUTH2_CLIENT_ID")
    OAUTH2_CLIENT_SECRET: str = Field(..., env="OAUTH2_CLIENT_SECRET")
    OAUTH2_REDIRECT_URI: str = Field(..., env="OAUTH2_REDIRECT_URI")

    # Redis settings
    REDIS_URL: str = Field(..., env="REDIS_URL")

    # RabbitMQ settings
    RABBITMQ_URL: str = Field(..., env="RABBITMQ_URL")

    # Logging settings
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

def get_settings() -> Settings:
    try:
        settings = Settings()
        return settings
    except ValidationError as e:
        # Log the error and raise an exception
        print(f"Configuration validation error: {e}")
        raise

# Example usage
if __name__ == "__main__":
    settings = get_settings()
    print(f"App Name: {settings.APP_NAME}")
    print(f"Debug Mode: {settings.DEBUG}")