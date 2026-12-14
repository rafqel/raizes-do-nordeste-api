from typing import Optional
from pydantic import BaseModel
from uuid import UUID
from app.modules.unidades.models import TipoCozinha

class UnidadeCreate(BaseModel):
    nome: str
    endereco: str
    regiao: str
    tipo_cozinha: TipoCozinha
    horario: str

class UnidadeResponse(BaseModel):
    id: UUID
    nome: str
    endereco: str
    regiao: str
    tipo_cozinha: TipoCozinha
    horario: str
    ativo: bool

    class Config:
        from_attributes = True
        
class UnidadeUpdate(BaseModel):
    nome: Optional[str] = None
    endereco: Optional[str] = None
    regiao: Optional[str] = None
    tipo_cozinha: Optional[TipoCozinha] = None
    horario: Optional[str] = None
    ativo: Optional[bool] = None