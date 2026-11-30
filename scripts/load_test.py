"""Teste de carga simples (só biblioteca padrão).

Gera tráfego misto contra a API: sucesso (2xx) e erros 4xx (404 e 400).
Uso: python scripts/load_test.py [--url http://localhost:8080] [--segundos 60] [--threads 10]
"""
import argparse
import json
import random
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor


def req(url: str, method: str = "GET", body: dict | None = None) -> int:
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method,
                               headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def worker(base: str, fim: float) -> Counter:
    c = Counter()
    while time.time() < fim:
        sorteio = random.random()
        if sorteio < 0.40:
            c[req(f"{base}/registros")] += 1
        elif sorteio < 0.65:
            c[req(f"{base}/registros", "POST", {"titulo": f"carga {random.randint(1, 9999)}"})] += 1
        elif sorteio < 0.80:
            c[req(f"{base}/registros/{random.randint(1, 50)}")] += 1   # parte vira 404
        elif sorteio < 0.90:
            c[req(f"{base}/registros", "POST", {"titulo": "   "})] += 1  # 400
        else:
            c[req(f"{base}/registros/999999", "DELETE")] += 1           # 404
    return c


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://localhost:8080")  # via Nginx
    p.add_argument("--segundos", type=int, default=60)
    p.add_argument("--threads", type=int, default=10)
    a = p.parse_args()

    inicio = time.time()
    fim = inicio + a.segundos
    with ThreadPoolExecutor(a.threads) as ex:
        resultados = list(ex.map(lambda _: worker(a.url, fim), range(a.threads)))

    total = sum(resultados, Counter())
    n = sum(total.values())
    print(f"{n} requisições em {time.time() - inicio:.1f}s ({n / a.segundos:.1f} req/s)")
    for status, qtd in sorted(total.items()):
        print(f"  {status}: {qtd}")


if __name__ == "__main__":
    main()
