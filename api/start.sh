#!/bin/bash

# Load env variables - prefer this to passing --env-file in uvicorn, because that *requires* the file to exist
echo "API_RELEASE_VERSION=$API_RELEASE_VERSION"

# Check if ENV_TYPE is "local"
if [ "$ENV_TYPE" = "local" ]; then
    # Run uvicorn for local development
    uvicorn api.main:app --reload --reload-dir . --no-server-header --host 0.0.0.0 --port ${API_PORT:-80}
else
    # Run uvicorn for other environments
    uvicorn api.main:app --log-level debug --proxy-headers --no-server-header --host 0.0.0.0 --port ${API_PORT:-80} 
fi