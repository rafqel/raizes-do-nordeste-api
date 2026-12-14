"""Modelos de pedido e itens (RF06, RF07, RN08).

ItemPedido armazena snapshot de `preco_unitario` para preservar histórico
financeiro mesmo que o preço local mude posteriormente.
"""
import uuid
from decimal import Decimal
from datetime import datetime, timezone
import enum
from sqlalchemy import String, Enum, Numeric, ForeignKey, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Canal(str, enum.Enum):
    """Canais de atendimento previstos no estudo de caso (RF06)."""
    APP = "APP"
    TOTEM = "TOTEM"
    BALCAO = "BALCAO"
    PICKUP = "PICKUP"

class StatusPedido(str, enum.Enum):
    """Estados válidos do ciclo de vida do pedido (RN08)."""
    AGUARDANDO_PAGAMENTO = "AGUARDANDO_PAGAMENTO"
    RECEBIDO = "RECEBIDO"
    EM_PREPARO = "EM_PREPARO"
    PRONTO = "PRONTO"
    ENTREGUE = "ENTREGUE"
    CANCELADO = "CANCELADO"

class Pedido(Base):
    __tablename__ = "pedidos"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    cliente_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"))
    unidade_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("unidades.id"))
    canal: Mapped[Canal] = mapped_column(Enum(Canal))
    status: Mapped[StatusPedido] = mapped_column(
        Enum(StatusPedido), default=StatusPedido.AGUARDANDO_PAGAMENTO
    )
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    itens: Mapped[list["ItemPedido"]] = relationship(
        back_populates="pedido", lazy="selectin", cascade="all, delete-orphan"
    )

class ItemPedido(Base):
    __tablename__ = "itens_pedido"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    pedido_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("pedidos.id"))
    produto_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("produtos.id"))
    quantidade: Mapped[int] = mapped_column(Integer)
    preco_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    pedido: Mapped["Pedido"] = relationship(back_populates="itens")