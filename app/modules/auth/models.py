"""Modelo de usuário e perfis de acesso (RF01)."""
import uuid
from sqlalchemy import String, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column
import enum
from app.core.database import Base

class Perfil(str, enum.Enum):
    """Perfis que definem permissões dentro da rede (RNF05 - RBAC)."""
    CLIENTE = "CLIENTE"
    ATENDENTE = "ATENDENTE"
    COZINHEIRO = "COZINHEIRO"
    GERENTE = "GERENTE"
    MATRIZ = "MATRIZ"

class Usuario(Base):
    """Usuário autenticável do sistema."""
    __tablename__ = "usuarios"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(255)) # Nunca armazenar senha em texto puro
    perfil: Mapped[Perfil] = mapped_column(Enum(Perfil), default=Perfil.CLIENTE)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)