#!/bin/bash

# Load env variables - prefer this to passing --env-file in uvicorn, because that *requires* the file to exist
echo "W_EMBED_RELEASE_VERSION=$W_EMBED_RELEASE_VERSION"
PROCESSES=${W_EMBED_PROCESSES:-1}
THREADS=${W_EMBED_THREADS:-2}

# Check if ENV_TYPE is "local"
if [ "$ENV_TYPE" = "local" ]; then
    # Local environment settings
    # --watch . - used for reloading w_embed when code changes are detected
    # --watch-use-polling - this seems to react slower to code changes than the standard 
    #                       reloading method (gevent), but it's more reliable in Docker env.
    dramatiq --watch . --watch-use-polling --processes $PROCESSES --threads $THREADS workers.w_embed.main
else
    # Remote environment settings (AWS):
    dramatiq --processes $PROCESSES --threads $THREADS workers.w_embed.main
fi
