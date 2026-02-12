try:
    from .celery import app as celery_app
except Exception:  # pragma: no cover - allows startup before celery deps are installed
    celery_app = None

__all__ = ("celery_app",)
