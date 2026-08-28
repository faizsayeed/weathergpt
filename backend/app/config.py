from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "WeatherGPT"

    frontend_url: str = "http://localhost:3000"

    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()