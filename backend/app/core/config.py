import os

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = os.getenv("APP_NAME", "NextGen LMS API")
    api_prefix: str = os.getenv("API_PREFIX", "/api/v1")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./lms.db")
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "change-me-in-production")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))
    job_workers: int = int(os.getenv("JOB_WORKERS", "4"))
    sandbox_provider: str = os.getenv("SANDBOX_PROVIDER", "docker")
    sandbox_allow_mock_fallback: bool = os.getenv("SANDBOX_ALLOW_MOCK_FALLBACK", "true").lower() == "true"
    regulatory_search_enabled: bool = os.getenv("REGULATORY_SEARCH_ENABLED", "true").lower() == "true"
    regulatory_fetch_timeout_seconds: float = float(os.getenv("REGULATORY_FETCH_TIMEOUT_SECONDS", "12"))
    regulatory_max_documents: int = int(os.getenv("REGULATORY_MAX_DOCUMENTS", "5"))
    regulatory_max_pdfs: int = int(os.getenv("REGULATORY_MAX_PDFS", "3"))
    regulatory_pdf_pages: int = int(os.getenv("REGULATORY_PDF_PAGES", "2"))


settings = Settings()
