import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from pydantic import BaseModel

from app.db import get_conn, init_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Isca", lifespan=lifespan)


class NovaIsca(BaseModel):
    memo: str


@app.post("/tokens", status_code=201)
def criar_token(dados: NovaIsca):
    token_id = secrets.token_urlsafe(16)
    agora = datetime.now(timezone.utc).isoformat()

    conn = get_conn()
    conn.execute(
        "INSERT INTO tokens (id, kind, memo, created_at) VALUES (?, ?, ?, ?)",
        (token_id, "link", dados.memo, agora),
    )
    conn.commit()
    conn.close()

    return {"id": token_id, "memo": dados.memo, "url": f"/t/{token_id}"}



@app.get("/tokens")
def listar_tokens():
    conn = get_conn()
    linhas = conn.execute("SELECT * FROM tokens ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(linha) for linha in linhas]
