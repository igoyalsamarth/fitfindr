import dramatiq

from workers.w_parse.settings import settings


@dramatiq.actor
def print_version():
    print("Health check task, running on version: %s", settings.W_PARSE_RELEASE_VERSION)
    return None
