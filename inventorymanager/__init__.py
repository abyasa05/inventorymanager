from .celery import app as celery_app

# This ensures the Celery app is always imported when 
# Django starts so that shared_task will use this app.
__all__ = ('celery_app',)