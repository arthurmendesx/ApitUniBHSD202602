# Template de API RESTful (FastAPI + SQLite) - Multicamadas (Projeto A4)

> ✅ **Branch `multicamadas`:** o monolito foi refatorado em camadas. Veja **[MUDANCAS.md](MUDANCAS.md)** para o que foi feito e como executar (`uv sync` e `uv run uvicorn app.main:app --reload`).

> 💡 **AVISO IMPORTANTE:** Este repositório contém a estrutura base desenvolvida para o **Projeto A3** em formato **monolítico**. Todo o ciclo de vida da aplicação — conexão com o banco, estruturação de dados e roteamento — está concentrado em um único arquivo (`main.py`). Ao final deste documento, há um guia prático de como evoluir esta base para o **Projeto A4**, adotando uma arquitetura em múltiplas camadas.

Esta é uma API educacional desenvolvida em Python com o framework **FastAPI** e banco de dados relacional **SQLite**. Ela atende aos requisitos iniciais de persistência de dados e documentação automática, servindo como backend para integração com a UC de Usabilidade.

## 🛠 Tecnologias e Pré-requisitos

* **Python 3.8+**
* **uv** (Gerenciador de pacotes e projetos ultrarrápido para Python)
* **FastAPI** (Framework web de alta performance)
* **Uvicorn** (Servidor web ASGI)
* **SQLite** (Banco de dados relacional nativo do Python)

## ⚙️ Como configurar e executar (usando `uv`)

1. Clone este repositório para o seu ambiente local (ou abra no GitHub Codespaces).
2. No terminal, dentro da pasta do projeto, instale o **uv**
```bash
pip install uv
```
3. No terminal, dentro da pasta do projeto, inicialize o ambiente com o **uv** (isso criará o `pyproject.toml` e preparará o ambiente virtual isolado):
   ```bash
   uv init
   ```
4. Adicione as dependências do projeto. O **uv** fará o download e a instalação em frações de segundo:
   ```bash
   uv add fastapi uvicorn
   ```
5. Inicie o servidor local da API utilizando o comando `run` do **uv**:
   ```bash
   uv run uvicorn main:app --reload
   ```
   *(Na primeira execução, o banco de dados será criado automaticamente na mesma pasta).*

6. O servidor estará rodando em: `http://127.0.0.1:8000`

## 📖 Documentação e Testes (Swagger UI)

A API possui documentação interativa gerada automaticamente. Você não precisa de ferramentas externas como Postman ou Insomnia para testar as rotas.

Com o servidor em execução, acesse no navegador:
👉 **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**

## 🚀 Resumo dos Endpoints Disponíveis

A API implementa o CRUD completo. Todos os endpoints estão definidos no arquivo `main.py`:

* **POST `/registros`**: Cria um novo registro no banco (Status `201 Created` ou `400 Bad Request`).
* **GET `/registros`**: Retorna a lista com todos os registros salvos (Status `200 OK`).
* **GET `/registros/{id}`**: Busca os detalhes de um registro específico (Status `200 OK` ou `404 Not Found`).
* **PUT `/registros/{id}`**: Atualiza os dados de um registro existente (Status `200 OK` ou `404 Not Found`).
* **DELETE `/registros/{id}`**: Exclui um registro do banco de dados (Status `200 OK` ou `404 Not Found`).

---

## 🏗️ Guia de Evolução: Do Monolito (A3) para Múltiplas Camadas (A4)

Manter todo o código em um único arquivo (`main.py`) é excelente para o aprendizado inicial e testes rápidos, mas torna a manutenção difícil conforme o sistema cresce. 

Para o **Projeto A4**, o grupo deverá refatorar este monolito em uma **arquitetura de múltiplas camadas**. Siga estes passos para organizar a casa:

1. **Isole o Banco de Dados (`database.py`)**
   * Crie um novo arquivo chamado `database.py`.
   * Mova para ele toda a lógica de conexão com o SQLite (a criação da `engine`, do `cursor` ou a configuração do ORM que estiverem usando) e a função que cria as tabelas iniciais.
   * *Analogia:* Este será o almoxarifado exclusivo do seu sistema.

2. **Separe os Contratos de Dados (`models.py`)**
   * Crie um arquivo `models.py`.
   * Recorte do seu `main.py` todas as classes que herdam de `BaseModel` do Pydantic (como `RegistroCreate`, `RegistroResponse`, etc.) e cole neste novo arquivo.
   * *Analogia:* Este arquivo será o setor de controle de qualidade, ditando o que pode entrar ou sair do sistema.

3. **Limpe as Rotas (`main.py`)**
   * O seu `main.py` agora deve ficar muito mais limpo.
   * Mantenha apenas a inicialização do FastAPI (`app = FastAPI()`) e as funções de rota (os `@app.get`, `@app.post`, etc.).
   * No topo do `main.py`, importe os módulos que você acabou de criar:
     ```python
     from database import conectar_banco, criar_tabelas
     from models import RegistroCreate, RegistroResponse
     ```

Após essa divisão, seu código estará preparado para escalar, integrando facilmente novas funcionalidades de segurança, como um proxy reverso Nginx, de forma totalmente estruturada e profissional.

---

## 📈 Observabilidade (Prometheus + Grafana + Loguru)

> Branch `observabilidade`. A API expõe métricas em `/metrics`, o **Prometheus** coleta a cada 5s e o **Grafana** exibe um dashboard já provisionado. Logs estruturados com **Loguru**.

### Arquitetura

```mermaid
flowchart LR
    U[Cliente / load_test.py] -->|HTTP :8000| API
    subgraph API[FastAPI]
        MW[ObservabilidadeMiddleware<br/>métricas + logs] --> R[Rotas → Serviço → Repositório → SQLite]
        M["/metrics"]
    end
    MW -->|logs| L[(stdout + logs/api.log JSON)]
    P[Prometheus :9090] -->|scrape 5s| M
    G[Grafana :3000] -->|PromQL| P
```

| Componente | Arquivo | Papel |
|---|---|---|
| Métricas | `app/core/metrics.py` | Middleware que mede toda requisição e expõe `/metrics` |
| Logs | `app/core/logging.py` | Loguru: console colorido + `logs/api.log` em JSON com rotação (10 MB / 7 dias) |
| Coleta | `monitoring/prometheus/prometheus.yml` | Job `fastapi` lendo `api:8000/metrics` |
| Visualização | `monitoring/grafana/provisioning/` + `dashboards/api-dashboard.json` | Datasource e dashboard carregados automaticamente |
| Orquestração | `Dockerfile` + `docker-compose.yml` | Sobe `api`, `prometheus` e `grafana` |
| Carga | `scripts/load_test.py` | Gera tráfego misto (2xx, 400, 404) |

### Métricas expostas

| Métrica | Tipo | Labels |
|---|---|---|
| `http_requests_total` | Counter | `method`, `path`, `status` |
| `http_request_duration_seconds` | Histogram | `method`, `path` |
| `http_requests_in_progress` | Gauge | — |

O label `path` usa o **template da rota** (`/registros/{registro_id}`), e não o ID real, para não explodir a cardinalidade.

### Dashboard (3 painéis)

| Painel | PromQL |
|---|---|
| Vazão (req/s) | `sum(rate(http_requests_total[1m]))` |
| Taxa de erros 4xx / 5xx | `sum(rate(http_requests_total{status=~"4.."}[1m]))` e `{status=~"5.."}` |
| Latência média | `sum(rate(http_request_duration_seconds_sum[1m])) / sum(rate(http_request_duration_seconds_count[1m]))` |

### Como executar (Codespaces ou local com Docker)

```bash
docker compose up -d --build
python scripts/load_test.py --segundos 60   # opcional: gera tráfego
```

| Serviço | URL | Acesso |
|---|---|---|
| API / Swagger | http://localhost:8000/docs | — |
| Métricas | http://localhost:8000/metrics | — |
| Prometheus | http://localhost:9090 (Status → Targets deve mostrar `UP`) | — |
| Grafana | http://localhost:3000 → dashboard **API FastAPI - Observabilidade** | admin / admin |

> No Codespaces, as portas 8000, 9090 e 3000 aparecem na aba **Ports**; abra-as por lá.

### Validação (teste de carga)

40 s, 8 threads, com Prometheus coletando:

| | Antes da correção | Depois |
|---|---|---|
| Vazão | 52 req/s | **209 req/s** |
| Erros 5xx | 1.838 (87%) | **0** |
| Erros 4xx (esperados no teste) | 22 | 1.682 |
| Latência média | 125 ms | **36 ms** |

**Bug encontrado graças à observabilidade:** sob concorrência, a dependência `get_db` abria a conexão SQLite em uma thread do threadpool e fechava em outra, e o SQLite recusava (`ProgrammingError: SQLite objects created in a thread can only be used in that same thread`). O painel de 5xx e o traceback no `logs/api.log` apontaram a causa. A correção foi `sqlite3.connect(..., check_same_thread=False, timeout=10)` em `app/core/database.py`: cada requisição continua com sua própria conexão, e o `timeout` evita `database is locked` em escritas simultâneas.
