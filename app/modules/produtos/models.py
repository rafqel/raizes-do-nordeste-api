"""Catálogo central de produtos (RF03, RN02).

Campos `sazonal`, `periodo_inicio` e `periodo_fim` controlam disponibilidade
temporal (ex.: período junino) sem intervenção manual no cardápio.
"""
import uuid
from datetime import date
from decimal import Decimal
from sqlalchemy import String, Boolean, Date, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class Produto(Base):
    __tablename__ = "produtos"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    nome: Mapped[str] = mapped_column(String(100))
    descricao: Mapped[str] = mapped_column(String(255))
    categoria: Mapped[str] = mapped_column(String(50))
    preco_base: Mapped[Decimal] = mapped_column(Numeric(10, 2)) # Preço de referência da franquia
    sazonal: Mapped[bool] = mapped_column(Boolean, default=False)
    periodo_inicio: Mapped[date] = mapped_column(Date, nullable=True)
    periodo_fim: Mapped[date] = mapped_column(Date, nullable=True)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)