"""Integração desacoplada com provedor de pagamento externo (RF08, RN04).

O sistema principal não processa cartão/PIX diretamente: apenas solicita a
transação, registra o estado e aguarda confirmação por webhook (RNF04).
"""
import uuid
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.dependencies import check_role
from app.modules.auth.models import Usuario, Perfil
from app.modules.pedidos.models import Pedido, StatusPedido
from app.modules.pagamentos.models import Pagamento, StatusPagamento
from app.modules.pagamentos.schemas import PagamentoResponse, WebhookPagamento

router = APIRouter(tags=["Pagamentos"])

@router.post("/pedidos/{pedido_id}/pagamento", response_model=PagamentoResponse, status_code=status.HTTP_201_CREATED)
async def solicitar_pagamento(
    pedido_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.CLIENTE, Perfil.ATENDENTE]))
):
    """Solicita pagamento ao provedor externo (simulado) para o pedido (RF08).

    Idempotente por pedido: se já existe transação, retorna a existente.
    Só permite solicitação enquanto o pedido está AGUARDANDO_PAGAMENTO.
    """
    pedido = (await db.execute(select(Pedido).where(Pedido.id == pedido_id))).scalar_one_or_none()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    if pedido.status != StatusPedido.AGUARDANDO_PAGAMENTO:
        raise HTTPException(status_code=409, detail="Pedido não está aguardando pagamento")

    existente = (await db.execute(
        select(Pagamento).where(Pagamento.pedido_id == pedido_id)
    )).scalar_one_or_none()
    if existente:
        return existente

    # Gera identificador da transação no provedor simulado (ambiente de testes)
    tx_id = f"mock_{uuid.uuid4().hex[:12]}"
    pagamento = Pagamento(
        pedido_id=pedido.id,
        provedor="MOCK_PAY",
        transaction_id=tx_id,
        status=StatusPagamento.PENDENTE,
        valor=pedido.total,
        payload={"instrucao": "Enviar confirmação via webhook /webhooks/pagamento"},
    )
    db.add(pagamento)
    await db.commit()
    await db.refresh(pagamento)
    return pagamento

@router.post("/webhooks/pagamento")
async def webhook_pagamento(dados: WebhookPagamento, db: AsyncSession = Depends(get_db)):
    """Recebe callback do provedor e atualiza pagamento/pedido (RF08, RN04, RNF04).

    - Idempotência: eventos repetidos com o mesmo status são ignorados.
    - RN04: pedido só avança para RECEBIDO após CONFIRMADO.
    - Em produção, validar assinatura HMAC do provedor antes de processar.
    """
    pagamento = (await db.execute(
        select(Pagamento).where(
            Pagamento.transaction_id == dados.transaction_id,
            Pagamento.pedido_id == dados.pedido_id,
        )
    )).scalar_one_or_none()
    if not pagamento:
        raise HTTPException(status_code=404, detail="Transação não encontrada")

    if pagamento.status == dados.status:
        return {"status": "ignorado", "motivo": "evento já processado"}

    pagamento.status = dados.status
    if dados.payload:
        pagamento.payload = dados.payload

    pedido = (await db.execute(select(Pedido).where(Pedido.id == dados.pedido_id))).scalar_one()

    if dados.status == StatusPagamento.CONFIRMADO and pedido.status == StatusPedido.AGUARDANDO_PAGAMENTO:
        pedido.status = StatusPedido.RECEBIDO # RN04
    elif dados.status == StatusPagamento.RECUSADO and pedido.status == StatusPedido.AGUARDANDO_PAGAMENTO:
        pedido.status = StatusPedido.CANCELADO

    await db.commit()
    return {"status": "processado", "pedido_status": pedido.status.value}