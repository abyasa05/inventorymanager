# core/celery.py
import os
from celery import Celery

# 1. Set the default Django settings module. 
# This allows Celery to read your core/settings.py file.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventorymanager.settings')

# 2. Create the Celery application instance. 
# It's best practice to name this after your main project folder.
app = Celery('inventorymanager')

# 3. Load configurations from Django's settings.py.
# Using a namespace='CELERY' means all celery-related configuration keys
# in your settings.py must start with 'CELERY_' (e.g., CELERY_BROKER_URL).
app.config_from_object('django.conf:settings', namespace='CELERY')

# 4. Auto-discover tasks in all installed apps.
# Celery will automatically look for a 'tasks.py' file inside your 
# 'inventory' and 'notifications' directories.
app.autodiscover_tasks()

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    # A simple debug task to verify Celery is running correctly
    print(f'Request: {self.request!r}')