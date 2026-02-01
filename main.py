import uvicorn
import os
from app.core.config import get_settings
from app.core.logger import logger

def main():
    settings = get_settings()
    logger.info(f"Starting DistributedComputePoC Node...")
    logger.info(f"Role: {settings.ROLE}")
    logger.info(f"Node ID: {settings.NODE_ID}")

    # Determine which app to run based on ROLE
    if settings.ROLE == "GATEWAY":
        app_module = "app.main_gateway:app"
        port = 8000 # Default gateway port
    elif settings.ROLE == "WORKER":
        app_module = "app.main_worker:app"
        # In a real dynamic scenario, port handles might be different or via env, 
        # but standardized docker containers often use 8000 internally.
        port = 8000 
    else:
        logger.error(f"Unknown ROLE: {settings.ROLE}")
        return

    # Start Uvicorn
    # host="0.0.0.0" is critical for Docker
    uvicorn.run(app_module, host="0.0.0.0", port=port, reload=False)

if __name__ == "__main__":
    main()
