from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """application configuration settings"""
    
    database_url: str = "postgresql://postgres:postgres@localhost:5432/population_db"
    ors_api_key: str = ""
    ors_base_url: str = "https://api.openrouteservice.org"
    
    # cors settings
    cors_origins: list[str] = ["http://localhost:3000"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

