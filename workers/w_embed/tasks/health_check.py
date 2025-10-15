import dramatiq

from workers.w_embed.settings import settings


@dramatiq.actor
def print_version():
    print("Health check task, running on version: %s", settings.W_EMBED_RELEASE_VERSION)
    return None
