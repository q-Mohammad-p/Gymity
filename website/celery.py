import os

from celery import Celery
from celery.schedules import crontab
from kombu import Exchange, Queue

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "website.settings")


app = Celery("website")


app.config_from_object("django.conf:settings", namespace="CELERY")

app.autodiscover_tasks()


app.conf.task_default_queue = "default"
app.conf.task_default_exchange_type = "topic"
app.conf.task_default_routing_key = "default"
app.conf.task_default_exchange = "default"

notification_exchange = Exchange("notification", type="direct")

app.conf.task_queues = (
    Queue("default"),
    Queue(
        "notification_tasks",
        notification_exchange,
        routing_key="notification",
        queue_arguments={"x-max-priority": 2},
    ),
    Queue("high_priority_tasks", routing_key="high.#"),
)


@app.on_after_finalize.connect
def setup_periodic_tasks(sender: Celery, **kwargs):
    from memberships.tasks import expired_memberships_management

    sender.add_periodic_task(
        crontab(minute=0, hour=0),
        expired_memberships_management.s(),
        name="daily_midnight_memberships_management",
    )
