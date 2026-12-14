from pydantic import BaseModel
from uuid import UUID
from decimal import Decimal
from app.modules.pagamentos.models import StatusPagamento

class PagamentoResponse(BaseModel):
    id: UUID
    pedido_id: UUID
    provedor: str
    transaction_id: str | None
    status: StatusPagamento
    valor: Decimal

    class Config:
        from_attributes = True

class WebhookPagamento(BaseModel):
    transaction_id: str
    pedido_id: UUID
    status: StatusPagamento
    payload: dict | None = None