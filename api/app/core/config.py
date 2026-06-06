from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Lee las variables desde el archivo .env para ser usadas llamando la clase."""
   
    GOOGLE_API_KEY:  str
    DATABASE_URL:    str
    EMBEDDING_MODEL: str
    DATA_PATH:       str
 
    class Config:
        env_file          = ".env"
        env_file_encoding = "utf-8"