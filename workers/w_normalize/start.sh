#!/bin/bash

# Load env variables - prefer this to passing --env-file in uvicorn, because that *requires* the file to exist
echo "W_NORMALIZE_RELEASE_VERSION=$W_NORMALIZE_RELEASE_VERSION"
PROCESSES=${W_NORMALIZE_PROCESSES:-1}
THREADS=${W_NORMALIZE_THREADS:-2}

# Check if ENV_TYPE is "local"
if [ "$ENV_TYPE" = "local" ]; then
    # Local environment settings
    # --watch . - used for reloading w_normalize when code changes are detected
    # --watch-use-polling - this seems to react slower to code changes than the standard 
    #                       reloading method (gevent), but it's more reliable in Docker env.
    dramatiq --watch . --watch-use-polling --processes $PROCESSES --threads $THREADS workers.w_normalize.main
else
    # Remote environment settings (AWS):
    dramatiq --processes $PROCESSES --threads $THREADS workers.w_normalize.main
fi
