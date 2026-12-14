"""Endpoints de cadastro e autenticação de usuários (RF01)."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import gerar_hash_senha, verificar_senha, criar_access_token
from app.modules.auth.models import Usuario
from app.modules.auth.schemas import UsuarioCreate, UsuarioResponse, TokenResponse

router = APIRouter(prefix="/auth", tags=["Autenticação"])

@router.post("/register", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def registrar_usuario(dados: UsuarioCreate, db: AsyncSession = Depends(get_db)):
    """Cadastra um novo usuário com senha criptografada.

    Retorna 400 quando o e-mail já está em uso (unicidade de conta).
    """
    result = await db.execute(select(Usuario).where(Usuario.email == dados.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")
    
    novo_usuario = Usuario(
        nome=dados.nome,
        email=dados.email,
        senha_hash=gerar_hash_senha(dados.senha),
        perfil=dados.perfil
    )
    db.add(novo_usuario)
    await db.commit()
    await db.refresh(novo_usuario)
    return novo_usuario

@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """Autentica o usuário e emite token JWT.

    Utiliza OAuth2PasswordRequestForm para compatibilidade com o fluxo
    de autorização do Swagger. O campo `username` recebe o e-mail.
    Retorna 401 para credenciais inválidas.
    """
    result = await db.execute(select(Usuario).where(Usuario.email == form_data.username))
    usuario = result.scalar_one_or_none()
    
    if not usuario or not verificar_senha(form_data.password, usuario.senha_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    
    token = criar_access_token({"sub": str(usuario.id), "perfil": usuario.perfil.value})
    return {"access_token": token, "token_type": "bearer"}