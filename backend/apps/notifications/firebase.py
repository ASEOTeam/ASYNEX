import logging
import os
from pathlib import Path
import re
from django.conf import settings
import firebase_admin
from firebase_admin import credentials

logger = logging.getLogger(__name__)
_WIN_ENV_VAR_RE = re.compile(r"%([A-Za-z_][A-Za-z0-9_]*)%")


def _expand_cross_platform_env_vars(raw_value: str) -> str:
    """
    Expands both Windows-style `%VAR%` and POSIX-style `$VAR` / `${VAR}`
    environment variables on any operating system, plus leading `~`.
    """
    win_expanded = _WIN_ENV_VAR_RE.sub(
        lambda match: os.environ.get(match.group(1), match.group(0)),
        raw_value,
    )
    return os.path.expanduser(os.path.expandvars(win_expanded))


def resolve_firebase_credentials_path(raw_path: str | None = None) -> Path | None:
    """
    Resolves `FIREBASE_CREDENTIALS_PATH` from settings (or explicit `raw_path`),
    expanding Windows (`%USERPROFILE%`) and POSIX (`$HOME`, `~`) variables across
    platforms. Returns `None` if no path is configured.
    """
    value = (
        raw_path
        if raw_path is not None
        else getattr(settings, "FIREBASE_CREDENTIALS_PATH", "")
    )
    if not value or not str(value).strip():
        return None

    cleaned = str(value).strip().strip('"').strip("'")
    expanded = _expand_cross_platform_env_vars(cleaned)
    if not expanded:
        return None
    if os.name != "nt":
        expanded = expanded.replace("\\", "/")
    return Path(expanded)


def is_firebase_initialized() -> bool:
    """
    Returns True if the default Firebase Admin SDK app is already initialized.
    """
    return firebase_admin._DEFAULT_APP_NAME in firebase_admin._apps


def initialize_firebase_app(*, raise_on_missing: bool = True):
    """
    Initializes the default Firebase Admin SDK app once using
    `FIREBASE_CREDENTIALS_PATH` without sending any push notifications
    and without logging or exposing private key material.
    """
    if is_firebase_initialized():
        return firebase_admin.get_app()

    cred_path = resolve_firebase_credentials_path()
    if cred_path is None:
        return None

    if not cred_path.is_file():
        logger.warning(
            "Firebase Admin SDK credentials file was not found; skipping initialization."
        )
        if raise_on_missing:
            raise FileNotFoundError(
                "Configured FIREBASE_CREDENTIALS_PATH file does not exist."
            )
        return None

    certificate = credentials.Certificate(str(cred_path))
    app = firebase_admin.initialize_app(certificate)
    logger.info("Firebase Admin SDK initialized successfully.")
    return app
