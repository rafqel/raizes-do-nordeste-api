"""Configuração do acesso assíncrono ao PostgreSQL (RNF02, RNF03).

Define engine, fábrica de sessões e dependência get_db injetada nas rotas.
"""
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

# Engine assíncrona com pool gerenciado pelo SQLAlchemy
engine = create_async_engine(settings.DATABASE_URL, echo=True)

# Sessões sem expiração automática de atributos após commit
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

class Base(DeclarativeBase):
    """Classe base declarativa para todos os modelos ORM."""
    pass

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Fornece uma sessão por requisição e garante fechamento ao final."""
    async with AsyncSessionLocal() as session:
        yield session