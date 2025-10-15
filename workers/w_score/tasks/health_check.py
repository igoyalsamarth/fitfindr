import dramatiq

from workers.w_score.settings import settings


@dramatiq.actor
def print_version():
    print("Health check task, running on version: %s", settings.W_SCORE_RELEASE_VERSION)
    return None
