"""Endpoints de pedidos e máquina de estados (RF06, RF07, RN01, RN02, RN08)."""
from uuid import UUID
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_

from app.core.database import get_db
from app.core.dependencies import check_role
from app.modules.auth.models import Usuario, Perfil
from app.modules.unidades.models import Unidade
from app.modules.produtos.models import Produto
from app.modules.cardapio.models import CardapioItem
from app.modules.pedidos.models import Pedido, ItemPedido, StatusPedido
from app.modules.pedidos.schemas import PedidoCreate, PedidoResponse, StatusUpdate

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])

# Máquina de estados válida (RN08)
TRANSICOES_VALIDAS = {
    StatusPedido.AGUARDANDO_PAGAMENTO: {StatusPedido.RECEBIDO, StatusPedido.CANCELADO},
    StatusPedido.RECEBIDO: {StatusPedido.EM_PREPARO, StatusPedido.CANCELADO},
    StatusPedido.EM_PREPARO: {StatusPedido.PRONTO, StatusPedido.CANCELADO},
    StatusPedido.PRONTO: {StatusPedido.ENTREGUE},
    StatusPedido.ENTREGUE: set(),
    StatusPedido.CANCELADO: set(),
}

@router.post("/", response_model=PedidoResponse, status_code=status.HTTP_201_CREATED)
async def criar_pedido(
    dados: PedidoCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.CLIENTE, Perfil.ATENDENTE]))
):
    """Registra pedido em qualquer canal de atendimento (RF06).

    Valida unidade ativa, existência de itens e disponibilidade de cada
    produto no cardápio da unidade (RN01) respeitando sazonalidade (RN02).
    O pedido nasce em AGUARDANDO_PAGAMENTO (RN04).
    """
    unidade = (await db.execute(
        select(Unidade).where(Unidade.id == dados.unidade_id, Unidade.ativo == True)
    )).scalar_one_or_none()
    if not unidade:
        raise HTTPException(status_code=404, detail="Unidade não encontrada ou inativa")

    if not dados.itens:
        raise HTTPException(status_code=400, detail="Pedido deve ter ao menos um item")

    hoje = date.today()
    itens_db = []
    total = Decimal("0.00")

    # 2. Valida cada item contra o cardápio da unidade + sazonalidade (RN01 e RN02)
    for item in dados.itens:
        stmt = (
            select(CardapioItem)
            .join(Produto, Produto.id == CardapioItem.produto_id)
            .where(
                CardapioItem.unidade_id == dados.unidade_id,
                CardapioItem.produto_id == item.produto_id,
                CardapioItem.disponivel == True,
                Produto.ativo == True,
                or_(
                    Produto.sazonal == False,
                    and_(
                        Produto.sazonal == True,
                        Produto.periodo_inicio <= hoje,
                        Produto.periodo_fim >= hoje,
                    ),
                ),
            )
        )
        cardapio_item = (await db.execute(stmt)).scalar_one_or_none()
        if not cardapio_item:
            raise HTTPException(
                status_code=400,
                detail=f"Produto {item.produto_id} indisponível nesta unidade",
            )

        preco_unit = cardapio_item.preco_local
        subtotal = preco_unit * item.quantidade
        total += subtotal
        itens_db.append(ItemPedido(
            produto_id=item.produto_id,
            quantidade=item.quantidade,
            preco_unitario=preco_unit,
            subtotal=subtotal,
        ))

    pedido = Pedido(
        cliente_id=current_user.id,
        unidade_id=dados.unidade_id,
        canal=dados.canal,
        status=StatusPedido.AGUARDANDO_PAGAMENTO,
        total=total,
        itens=itens_db,
    )
    db.add(pedido)
    await db.commit()
    await db.refresh(pedido)
    return pedido

@router.get("/", response_model=list[PedidoResponse])
async def listar_pedidos(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.CLIENTE, Perfil.ATENDENTE, Perfil.COZINHEIRO, Perfil.GERENTE, Perfil.MATRIZ]))
):
    """Lista pedidos.

    Cliente visualiza apenas os próprios pedidos, garantindo isolamento de
    dados (RNF06 - privacidade/LGPD). Perfis operacionais visualizam a fila.
    """
    stmt = select(Pedido).order_by(Pedido.criado_em.desc())
    if current_user.perfil == Perfil.CLIENTE:
        stmt = stmt.where(Pedido.cliente_id == current_user.id)
    return (await db.execute(stmt)).scalars().all()

@router.get("/{pedido_id}", response_model=PedidoResponse)
async def buscar_pedido(
    pedido_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.CLIENTE, Perfil.ATENDENTE, Perfil.COZINHEIRO, Perfil.GERENTE, Perfil.MATRIZ]))
):
    """Consulta pedido por ID com verificação de propriedade (RNF06)."""
    pedido = (await db.execute(select(Pedido).where(Pedido.id == pedido_id))).scalar_one_or_none()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    if current_user.perfil == Perfil.CLIENTE and pedido.cliente_id != current_user.id:
        raise HTTPException(status_code=403, detail="Você só pode ver seus próprios pedidos")
    return pedido

@router.patch("/{pedido_id}/status", response_model=PedidoResponse)
async def atualizar_status(
    pedido_id: UUID,
    dados: StatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.COZINHEIRO, Perfil.GERENTE, Perfil.MATRIZ]))
):
    """Atualiza o status do pedido respeitando a máquina de estados (RN08).

    Retorna 409 quando a transição solicitada é inválida.
    """
    pedido = (await db.execute(select(Pedido).where(Pedido.id == pedido_id))).scalar_one_or_none()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    if dados.status not in TRANSICOES_VALIDAS[pedido.status]:
        raise HTTPException(
            status_code=409,
            detail=f"Transição inválida de {pedido.status.value} para {dados.status.value}"
        )

    pedido.status = dados.status
    await db.commit()
    await db.refresh(pedido)
    return pedido