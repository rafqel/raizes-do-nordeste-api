"""Schemas de entrada/saída do módulo de autenticação (validação Pydantic)."""
from pydantic import BaseModel, EmailStr
from uuid import UUID
from app.modules.auth.models import Perfil

class UsuarioCreate(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    perfil: Perfil = Perfil.CLIENTE

class UsuarioResponse(BaseModel):
    id: UUID
    nome: str
    email: EmailStr
    perfil: Perfil

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    email: EmailStr
    senha: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"