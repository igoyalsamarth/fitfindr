import dramatiq

from workers.w_normalize.settings import settings


@dramatiq.actor
def print_version():
    print("Health check task, running on version: %s", settings.W_NORMALIZE_RELEASE_VERSION)
    return None
