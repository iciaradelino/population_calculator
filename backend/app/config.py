from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    """application configuration settings"""
    
    database_url: str = "postgresql://postgres:postgres@localhost:5432/population_db"
    ors_api_key: str = ""
    ors_base_url: str = "https://api.heigit.org/openrouteservice"
    
    # cors settings - allow vercel domains in production
    @property
    def cors_origins(self) -> list[str]:
        """get cors origins from environment or use defaults"""
        origins_str = os.getenv("CORS_ORIGINS", "http://localhost:3000")
        return [origin.strip() for origin in origins_str.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

