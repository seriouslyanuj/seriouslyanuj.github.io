import logging
import os
import smtplib
import time
from collections import deque
from dataclasses import dataclass
from email.message import EmailMessage
from threading import Lock
from email_validator import EmailNotValidError, validate_email

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field, field_validator
from fastapi.exceptions import RequestValidationError


logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("portfolio")


@dataclass(frozen=True)
class Settings:
    allowed_origins: tuple[str, ...] = ("http://localhost:3000",)
    mail_enabled: bool = False
    mail_recipient_email: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""

    @classmethod
    def from_environment(cls) -> "Settings":
        origins = tuple(
            origin.strip()
            for origin in os.getenv(
                "ALLOWED_ORIGINS", "http://localhost:3000"
            ).split(",")
            if origin.strip()
        )
        return cls(
            allowed_origins=origins,
            mail_enabled=os.getenv("MAIL_ENABLED", "false").lower()
            in {"true", "1", "yes"},
            mail_recipient_email=os.getenv("MAIL_RECIPIENT_EMAIL", ""),
            smtp_host=os.getenv("SMTP_HOST", ""),
            smtp_port=int(os.getenv("SMTP_PORT", "587")),
            smtp_username=os.getenv("SMTP_USERNAME", ""),
            smtp_password=os.getenv("SMTP_PASSWORD", ""),
            smtp_from_email=os.getenv("SMTP_FROM_EMAIL", ""),
        )


class ContactRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    message: str = Field(min_length=10, max_length=2000)
    website: str = Field(default="", max_length=200)

    @field_validator("name", "email", "message", mode="before")
    @classmethod
    def strip_strings(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value:
            raise ValueError("Name is required")
        return value

    @field_validator("email")
    @classmethod
    def validate_email_address(cls, value: str) -> str:
        if not value:
            raise ValueError("Email is required")
        try:
            return validate_email(value, check_deliverability=False).normalized
        except EmailNotValidError as exc:
            raise ValueError("Please provide a valid email address") from exc

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        if not value:
            raise ValueError("Message is required")
        return value


class ContactResponse(BaseModel):
    success: bool
    message: str


class ContactRateLimiter:
    def __init__(
        self,
        max_requests: int = 5,
        window_seconds: int = 60,
        max_clients: int = 10_000,
    ) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.max_clients = max_clients
        self._requests: dict[str, deque[float]] = {}
        self._last_cleanup = time.monotonic()
        self._lock = Lock()

    def is_limited(self, client: str) -> bool:
        now = time.monotonic()
        cutoff = now - self.window_seconds

        with self._lock:
            if now - self._last_cleanup >= self.window_seconds:
                expired_clients = [
                    address
                    for address, timestamps in self._requests.items()
                    if not timestamps or timestamps[-1] <= cutoff
                ]
                for address in expired_clients:
                    del self._requests[address]
                self._last_cleanup = now

            timestamps = self._requests.get(client)
            if timestamps is None:
                if len(self._requests) >= self.max_clients:
                    return True
                timestamps = deque()
                self._requests[client] = timestamps
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= self.max_requests:
                return True

            timestamps.append(now)
            return False


def send_contact_email(request: ContactRequest, settings: Settings) -> None:
    sender = settings.smtp_from_email or settings.smtp_username
    if not settings.smtp_host or not sender or not settings.mail_recipient_email:
        raise RuntimeError(
            "Email is enabled but SMTP host, sender, or recipient is not configured"
        )

    email = EmailMessage()
    email["To"] = settings.mail_recipient_email
    email["From"] = sender
    email["Reply-To"] = request.email
    email["Subject"] = f"Portfolio Contact: {request.name}"
    email.set_content(
        f"Name: {request.name}\n"
        f"Email: {request.email}\n\n"
        f"Message:\n{request.message}"
    )

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as smtp:
        smtp.starttls()
        if settings.smtp_username:
            smtp.login(settings.smtp_username, settings.smtp_password)
        smtp.send_message(email)


def create_app(settings: Settings | None = None) -> FastAPI:
    app = FastAPI(title="Portfolio API")
    app.state.settings = settings or Settings.from_environment()
    app.state.contact_rate_limiter = ContactRateLimiter()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(app.state.settings.allowed_origins),
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        started_at = time.perf_counter()
        logger.info("Request started method=%s path=%s", request.method, request.url.path)
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = (time.perf_counter() - started_at) * 1000
            logger.exception(
                "Request failed method=%s path=%s duration_ms=%.2f",
                request.method,
                request.url.path,
                duration_ms,
            )
            raise

        duration_ms = (time.perf_counter() - started_at) * 1000
        logger.info(
            "Request completed method=%s path=%s status=%s duration_ms=%.2f",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response

    @app.exception_handler(RequestValidationError)
    async def handle_validation_errors(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        messages = ", ".join(error["msg"] for error in exc.errors())
        logger.warning(
            "Request validation failed path=%s errors=%s",
            _request.url.path,
            messages,
        )
        response = ContactResponse(success=False, message=messages)
        return JSONResponse(status_code=400, content=response.model_dump())

    @app.exception_handler(Exception)
    async def handle_unexpected_errors(
        _request: Request, exc: Exception
    ) -> JSONResponse:
        logger.exception("Unexpected API error", exc_info=exc)
        response = ContactResponse(
            success=False,
            message="An unexpected error occurred. Please try again.",
        )
        return JSONResponse(status_code=500, content=response.model_dump())

    @app.get("/api/health", response_class=PlainTextResponse)
    def health() -> str:
        return "Portfolio Backend is running!"

    @app.post("/api/contact", response_model=ContactResponse)
    def send_message(payload: ContactRequest, http_request: Request):
        if payload.website:
            logger.warning("Rejected contact submission by honeypot")
            return JSONResponse(
                status_code=400,
                content=ContactResponse(
                    success=False,
                    message="Invalid contact form submission.",
                ).model_dump(),
            )

        client = (
            http_request.client.host
            if http_request.client is not None
            else "unknown"
        )
        if app.state.contact_rate_limiter.is_limited(client):
            logger.warning("Contact rate limit exceeded")
            return JSONResponse(
                status_code=429,
                content=ContactResponse(
                    success=False,
                    message="Too many submissions. Please wait a minute and try again.",
                ).model_dump(),
            )

        logger.info("Processing contact form submission")
        current_settings: Settings = app.state.settings

        if current_settings.mail_enabled:
            try:
                send_contact_email(payload, current_settings)
            except (OSError, RuntimeError, smtplib.SMTPException):
                logger.exception("Failed to process contact form")
                return JSONResponse(
                    status_code=503,
                    content=ContactResponse(
                        success=False,
                        message=(
                            "Sorry, there was an error processing your request. "
                            "Please try again later."
                        ),
                    ).model_dump(),
                )
            logger.info("Contact form email sent successfully")
            return ContactResponse(
                success=True,
                message="Thank you! Your message has been sent successfully.",
            )

        logger.warning(
            "Contact form unavailable because email delivery is disabled"
        )
        return JSONResponse(
            status_code=503,
            content=ContactResponse(
                success=False,
                message=(
                    "The contact form is temporarily unavailable. "
                    "Please try again later."
                ),
            ).model_dump(),
        )

    return app


app = create_app()
