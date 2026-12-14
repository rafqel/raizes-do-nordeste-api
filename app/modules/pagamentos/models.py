"""Modelo de transação de pagamento desacoplada (RF08, RNF04).

`transaction_id` é único para garantir idempotência de webhooks e evitar
processamento duplicado de confirmações.
"""
import uuid
from decimal import Decimal
from datetime import datetime, timezone
import enum
from sqlalchemy import String, Enum, Numeric, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class StatusPagamento(str, enum.Enum):
    PENDENTE = "PENDENTE"
    CONFIRMADO = "CONFIRMADO"
    RECUSADO = "RECUSADO"
    ESTORNADO = "ESTORNADO"

class Pagamento(Base):
    __tablename__ = "pagamentos"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    pedido_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("pedidos.id"), unique=True)
    provedor: Mapped[str] = mapped_column(String(50), default="MOCK_PAY")
    transaction_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=True)
    status: Mapped[StatusPagamento] = mapped_column(Enum(StatusPagamento), default=StatusPagamento.PENDENTE)
    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    payload: Mapped[dict] = mapped_column(JSON, nullable=True) # Resposta/contexto do provedor externo
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )