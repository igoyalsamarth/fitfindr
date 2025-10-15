import dramatiq

from workers.w_ingest.settings import settings


@dramatiq.actor
def print_version():
    print("Health check task, running on version: %s", settings.W_INGEST_RELEASE_VERSION)
    return None
