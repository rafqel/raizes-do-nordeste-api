"""Ponto de entrada da API Raízes do Nordeste.

Responsável por inicializar o FastAPI, configurar CORS (RNF08 - integração
com múltiplos canais/clientes), registrar routers e expor o healthcheck
(RNF01, RNF09).
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.database import get_db, engine, Base

# Importa todos os modelos para que o metadata do SQLAlchemy os registre
from app.modules.auth import models as auth_models
from app.modules.unidades import models as unidades_models
from app.modules.produtos import models as produtos_models
from app.modules.cardapio import models as cardapio_models
from app.modules.pedidos import models as pedidos_models
from app.modules.pagamentos import models as pagamentos_models

from app.modules.auth.router import router as auth_router
from app.modules.unidades.router import router as unidades_router
from app.modules.produtos.router import router as produtos_router
from app.modules.cardapio.router import router as cardapio_router
from app.modules.pedidos.router import router as pedidos_router
from app.modules.pagamentos.router import router as pagamentos_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Criação inicial do esquema no startup.

    No MVP utiliza-se create_all para agilizar a validação; em produção
    o controle de migrações é feito via Alembic (RNF10).
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="Raízes do Nordeste API",
    description="API Back-end para gestão de pedidos, cardápio e franquias.",
    version="0.1.0",
    lifespan=lifespan
)

# CORS liberado para facilitar prototipação e testes com múltiplos canais
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Infraestrutura"])
async def health_check(db: AsyncSession = Depends(get_db)):
    """Verifica disponibilidade da API e conectividade com o banco (RNF09)."""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "conectado"}
    except Exception:
        raise HTTPException(status_code=500, detail="Erro de conexão com o banco")


@app.get("/", include_in_schema=False)
async def root():
    return {"message": "Bem-vindo à API da Rede Raízes do Nordeste!"}


app.include_router(auth_router)
app.include_router(unidades_router)
app.include_router(produtos_router)
app.include_router(cardapio_router)
app.include_router(pedidos_router)
app.include_router(pagamentos_router)