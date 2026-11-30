"""Métricas Prometheus e middleware de observabilidade (métricas + logs por requisição)."""
import time

from fastapi import Request, Response
from loguru import logger
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from starlette.middleware.base import BaseHTTPMiddleware

REQUISICOES = Counter(
    "http_requests_total",
    "Total de requisições HTTP",
    ["method", "path", "status"],
)
LATENCIA = Histogram(
    "http_request_duration_seconds",
    "Latência das requisições HTTP em segundos",
    ["method", "path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5),
)
EM_ANDAMENTO = Gauge("http_requests_in_progress", "Requisições sendo processadas agora")


def _rota(request: Request) -> str:
    """Usa o template da rota (/registros/{registro_id}) para não explodir a cardinalidade."""
    route = request.scope.get("route")
    return getattr(route, "path", "nao_mapeada")


class ObservabilidadeMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path == "/metrics":
            return await call_next(request)

        inicio = time.perf_counter()
        EM_ANDAMENTO.inc()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        except Exception:
            logger.exception("Erro não tratado em {} {}", request.method, request.url.path)
            raise
        finally:
            duracao = time.perf_counter() - inicio
            path = _rota(request)
            EM_ANDAMENTO.dec()
            REQUISICOES.labels(request.method, path, str(status)).inc()
            LATENCIA.labels(request.method, path).observe(duracao)
            nivel = "ERROR" if status >= 500 else "WARNING" if status >= 400 else "INFO"
            logger.log(nivel, "{} {} -> {} ({:.1f} ms)", request.method, request.url.path,
                       status, duracao * 1000)


def metrics_endpoint() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
