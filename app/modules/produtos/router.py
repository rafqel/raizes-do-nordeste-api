"""Endpoints de catálogo de produtos (RF03)."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.dependencies import check_role
from app.modules.auth.models import Usuario, Perfil
from app.modules.produtos.models import Produto
from app.modules.produtos.schemas import ProdutoCreate, ProdutoResponse

router = APIRouter(prefix="/produtos", tags=["Produtos"])

@router.post("/", response_model=ProdutoResponse, status_code=status.HTTP_201_CREATED)
async def criar_produto(
    dados: ProdutoCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.MATRIZ]))
):
    """Cadastra produto no catálogo central; exclusivo da Matriz (RF03)."""
    novo_produto = Produto(**dados.model_dump())
    db.add(novo_produto)
    await db.commit()
    await db.refresh(novo_produto)
    return novo_produto

@router.get("/", response_model=list[ProdutoResponse])
async def listar_produtos(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.CLIENTE, Perfil.ATENDENTE, Perfil.GERENTE, Perfil.MATRIZ]))
):
    """Lista produtos ativos do catálogo central (RF03)."""
    result = await db.execute(select(Produto).where(Produto.ativo == True))
    return result.scalars().all()