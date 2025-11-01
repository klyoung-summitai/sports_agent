"""
Main Application Entry Point
FastAPI application with dependency injection and middleware.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import Settings
from .presentation.api.dependencies import set_container
from .presentation.api.routes import chat, profile, session, status, tools
from .presentation.container import Container

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting Sports Stats Agent...")
    
    # Load configuration
    settings = Settings()
    
    # Initialize container
    container = Container()
    await container.initialize(
        db_url=settings.database_url,
        redis_url=settings.redis_url,
        llm_provider_type=settings.llm_provider,
        llm_config={
            "api_key": settings.openai_api_key,
            "model": settings.llm_model,
            "base_url": settings.local_llm_url,
            "max_context_tokens": settings.max_context_tokens,
        },
    )
    
    # Set container in dependencies
    set_container(container)
    
    logger.info("Application started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Sports Stats Agent...")
    await container.shutdown()
    logger.info("Application shutdown complete")


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.
    """
    app = FastAPI(
        title="Sports Stats Agent",
        description="Conversational sports statistics system with natural language interface",
        version="1.0.0",
        lifespan=lifespan,
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Register routers
    app.include_router(chat.router)
    app.include_router(session.router)
    app.include_router(profile.router)
    app.include_router(tools.router)
    app.include_router(status.router)
    
    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "detail": str(exc) if app.debug else "An unexpected error occurred",
            },
        )
    
    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
