"""Endpoints do cardápio por unidade (RF04, RF05, RN01, RN02)."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from datetime import date
from uuid import UUID

from app.core.database import get_db
from app.core.dependencies import check_role
from app.modules.auth.models import Usuario, Perfil
from app.modules.cardapio.models import CardapioItem
from app.modules.cardapio.schemas import CardapioItemCreate, CardapioItemResponse
from app.modules.produtos.models import Produto

router = APIRouter(prefix="/unidades/{unidade_id}/cardapio", tags=["Cardápio"])

@router.post("/", response_model=CardapioItemResponse, status_code=status.HTTP_201_CREATED)
async def adicionar_item_cardapio(
    unidade_id: UUID,
    dados: CardapioItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.MATRIZ, Perfil.GERENTE]))
):
    """Vincula um produto ao cardápio da unidade com preço local (RF04)."""
    novo_item = CardapioItem(
        unidade_id=unidade_id,
        produto_id=dados.produto_id,
        preco_local=dados.preco_local
    )
    db.add(novo_item)
    await db.commit()
    await db.refresh(novo_item)
    return novo_item

@router.get("/", response_model=list[dict])
async def ver_cardapio_unidade(
    unidade_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.CLIENTE, Perfil.ATENDENTE, Perfil.GERENTE, Perfil.MATRIZ]))
):
    """Retorna o cardápio vigente da unidade (RF05).

    Aplica RN02 (sazonalidade): produtos sazonais só são exibidos se a data
    atual estiver dentro de [periodo_inicio, periodo_fim].
    Também exige disponibilidade do item na unidade (RN01) e produto ativo.
    """
    hoje = date.today()
    
    stmt = (
        select(Produto, CardapioItem.preco_local)
        .join(CardapioItem, Produto.id == CardapioItem.produto_id)
        .where(
            CardapioItem.unidade_id == unidade_id,
            CardapioItem.disponivel == True,
            Produto.ativo == True,
            or_(
                Produto.sazonal == False,
                and_(
                    Produto.sazonal == True,
                    Produto.periodo_inicio <= hoje,
                    Produto.periodo_fim >= hoje
                )
            )
        )
    )
    
    result = await db.execute(stmt)
    cardapio = []
    
    for produto, preco_local in result.all():
        cardapio.append({
            "id": produto.id,
            "nome": produto.nome,
            "descricao": produto.descricao,
            "categoria": produto.categoria,
            "preco": float(preco_local),
            "sazonal": produto.sazonal
        })
        
    return cardapio