"""Endpoints de gestão de unidades da rede (RF02, RNF05)."""
from fastapi import HTTPException
from app.modules.unidades.schemas import UnidadeCreate, UnidadeResponse, UnidadeUpdate
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.dependencies import check_role
from app.modules.auth.models import Usuario, Perfil
from app.modules.unidades.models import Unidade
from app.modules.unidades.schemas import UnidadeCreate, UnidadeResponse

router = APIRouter(prefix="/unidades", tags=["Unidades"])

@router.post("/", response_model=UnidadeResponse, status_code=status.HTTP_201_CREATED)
async def criar_unidade(
    dados: UnidadeCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.MATRIZ]))
):
    """Cadastra nova unidade; restrito à Matriz/Franqueadora (RF02)."""
    nova_unidade = Unidade(**dados.model_dump())
    db.add(nova_unidade)
    await db.commit()
    await db.refresh(nova_unidade)
    return nova_unidade

@router.get("/", response_model=list[UnidadeResponse])
async def listar_unidades(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.CLIENTE, Perfil.ATENDENTE, Perfil.GERENTE, Perfil.MATRIZ]))
):
    """Lista unidades ativas para consulta de cardápio e operação (RF05)."""
    result = await db.execute(select(Unidade).where(Unidade.ativo == True))
    return result.scalars().all()

@router.get("/{unidade_id}", response_model=UnidadeResponse)
async def buscar_unidade(
    unidade_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.CLIENTE, Perfil.ATENDENTE, Perfil.GERENTE, Perfil.MATRIZ]))
):
    """Consulta dados de uma unidade específica."""
    result = await db.execute(select(Unidade).where(Unidade.id == unidade_id))
    unidade = result.scalar_one_or_none()
    if not unidade:
        raise HTTPException(status_code=404, detail="Unidade não encontrada")
    return unidade

@router.patch("/{unidade_id}", response_model=UnidadeResponse)
async def atualizar_unidade(
    unidade_id: str,
    dados: UnidadeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(check_role([Perfil.MATRIZ]))
):
    """Atualiza parcialmente uma unidade; restrito à Matriz (RF02)."""
    result = await db.execute(select(Unidade).where(Unidade.id == unidade_id))
    unidade = result.scalar_one_or_none()
    if not unidade:
        raise HTTPException(status_code=404, detail="Unidade não encontrada")
    
    # Atualiza apenas os campos enviados
    update_data = dados.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(unidade, key, value)
    
    await db.commit()
    await db.refresh(unidade)
    return unidade