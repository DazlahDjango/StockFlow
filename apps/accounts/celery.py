from celery.schedules import crontab

from apps.accounts.tasks import beat_schedule as accounts_beat_schedule


def register_tasks(app):
    app.autodiscover_tasks(["apps.accounts"], related_name="tasks", force=True)
    return app


def register_beat_schedule(app):
    merged = dict(app.conf.beat_schedule or {})
    merged.update(accounts_beat_schedule())
    app.conf.beat_schedule = merged
    return app


def configure(app):
    register_tasks(app)
    register_beat_schedule(app)
    return app