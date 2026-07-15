import argparse
import logging
import os
from time import perf_counter

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.requests import Request
from starlette.responses import Response
import uvicorn

from src.config import get_settings, reset_settings_cache
from src.logging_config import setup_logging
from src.response import Result

logger = logging.getLogger("app")


def create_app() -> FastAPI:
    from src.auth.router import router as auth_router
    from src.user.router import router as user_router

    settings = get_settings()
    setup_logging()

    fastapi_app = FastAPI(title=settings.app_name, debug=settings.debug)

    fastapi_app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    fastapi_app.include_router(auth_router)
    fastapi_app.include_router(user_router)

    @fastapi_app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=Result.fail(code=422, msg="Validation error", data=exc.errors()).model_dump(),
        )

    @fastapi_app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=Result.fail(code=exc.status_code, msg=str(exc.detail)).model_dump(),
        )

    @fastapi_app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content=Result.fail(code=500, msg="Internal Server Error").model_dump(),
        )

    @fastapi_app.middleware("http")
    async def log_requests(request: Request, call_next) -> Response:
        start = perf_counter()
        response = await call_next(request)
        cost_ms = (perf_counter() - start) * 1000
        logger.info(
            "%s %s -> %s %.2fms",
            request.method,
            request.url.path,
            response.status_code,
            cost_ms,
        )
        return response

    @fastapi_app.get("/")
    async def root():
        return {"message": "Hello World"}

    @fastapi_app.get("/health", tags=["health"])
    async def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return fastapi_app


app = create_app()


def set_environment(app_env: str) -> None:
    env_file = ".env" if app_env == "dev" else f".env.{app_env}"
    os.environ["APP_ENV"] = app_env
    os.environ["ENV_FILE"] = env_file
    reset_settings_cache()
    from src.database import reset_database_cache
    from src.redis_client import reset_redis_cache

    reset_database_cache()
    reset_redis_cache()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run FastAPI seed project")
    parser.add_argument("--env", choices=["dev", "test", "prod"], default="dev")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()

    set_environment(args.env)
    global app
    app = create_app()
    uvicorn_app = "src.main:app" if args.reload else app
    uvicorn.run(
        uvicorn_app,
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


if __name__ == "__main__":
    main()
