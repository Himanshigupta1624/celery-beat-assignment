import os
from celery import Celery
from django.conf import settings


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "proj.settings")


app = Celery("proj")
app.config_from_object("django.conf:settings", namespace="CELERY")
# autodiscover tasks in installed apps
app.autodiscover_tasks()


# optional: sensible defaults for retries/logging etc.
@app.task(bind=True)
def debug_task(self):
 print(f"Request: {self.request!r}")