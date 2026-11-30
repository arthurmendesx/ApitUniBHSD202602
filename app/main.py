"""Ponto de entrada: cria o app FastAPI, registra rotas e observabilidade."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from loguru import logger

from app.core.database import criar_tabelas
from app.core.logging import configurar_logs
from app.core.metrics import ObservabilidadeMiddleware, metrics_endpoint
from app.routes.registro_routes import router as registro_router

configurar_logs()


@asynccontextmanager
async def lifespan(_: FastAPI):
    criar_tabelas()  # substitui o @app.on_event("startup"), que está depreciado
    logger.info("API iniciada")
    yield
    logger.info("API finalizada")


app = FastAPI(
    title="API de Gerenciamento - Projeto A4 (Multicamadas)",
    description="FastAPI + SQLite organizada em camadas, com métricas Prometheus e logs Loguru.",
    version="2.1.0",
    lifespan=lifespan,
)

app.add_middleware(ObservabilidadeMiddleware)
app.include_router(registro_router)
app.add_api_route("/metrics", metrics_endpoint, methods=["GET"], include_in_schema=False)


@app.get("/health", tags=["Infra"])
def health():
    return {"status": "ok"}
