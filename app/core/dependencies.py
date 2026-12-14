"""Dependências de autenticação e autorização por perfil (RF01, RNF05).

Valida o token JWT recebido no header Authorization e aplica RBAC
(Role-Based Access Control) conforme os perfis definidos no domínio.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import jwt
from uuid import UUID

from app.core.database import get_db
from app.core.config import settings
from app.modules.auth.models import Usuario, Perfil

# Esquema OAuth2 Bearer compatível com o botão Authorize do Swagger
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme), 
    db: AsyncSession = Depends(get_db)
) -> Usuario:
    """Decodifica o JWT e retorna o usuário autenticado.

    Retorna 401 quando o token é inválido, expirado ou o usuário está inativo.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
        
    result = await db.execute(select(Usuario).where(Usuario.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    
    if user is None or not user.ativo:
        raise credentials_exception
    return user

def check_role(roles_permitidas: list[Perfil]):
    """Fábrica de dependências para restringir rotas por perfil (RNF05)."""
    async def role_checker(current_user: Usuario = Depends(get_current_user)):
        if current_user.perfil not in roles_permitidas:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso negado. Você não tem permissão para esta ação."
            )
        return current_user
    return role_checker