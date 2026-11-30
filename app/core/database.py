"""Camada de infraestrutura: conexão e criação das tabelas do SQLite."""
import os
import sqlite3
from collections.abc import Iterator

DB_PATH = os.getenv("DB_PATH", "banco_a3.db")


def conectar_banco() -> sqlite3.Connection:
    # check_same_thread=False: o FastAPI pode abrir e fechar a conexão de uma dependência
    # em threads diferentes do threadpool. Cada requisição tem sua própria conexão, então é seguro.
    # timeout: espera o lock em escritas concorrentes em vez de falhar na hora.
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
    conn.row_factory = sqlite3.Row  # acesso às colunas por nome
    return conn


def get_db() -> Iterator[sqlite3.Connection]:
    """Dependência do FastAPI: abre a conexão e garante o fechamento."""
    conn = conectar_banco()
    try:
        yield conn
    finally:
        conn.close()


def criar_tabelas() -> None:
    with conectar_banco() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS registros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT,
                ativo BOOLEAN DEFAULT TRUE
            )
            """
        )
