"""Modelo de unidade franqueada (RF02, RN03).

`tipo_cozinha` diferencia unidades com operação completa ou reduzida,
permitindo controlar a disponibilidade de produtos no cardápio.
"""
import uuid
from sqlalchemy import String, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column
import enum
from app.core.database import Base

class TipoCozinha(str, enum.Enum):
    """Indica a capacidade operacional da cozinha (RN03)."""
    COMPLETA = "COMPLETA"
    REDUZIDA = "REDUZIDA"

class Unidade(Base):
    __tablename__ = "unidades"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    nome: Mapped[str] = mapped_column(String(100))
    endereco: Mapped[str] = mapped_column(String(255))
    regiao: Mapped[str] = mapped_column(String(50))
    tipo_cozinha: Mapped[TipoCozinha] = mapped_column(Enum(TipoCozinha), default=TipoCozinha.COMPLETA)
    horario: Mapped[str] = mapped_column(String(50))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)