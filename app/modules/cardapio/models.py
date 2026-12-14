"""Associação Produto ↔ Unidade com preço local (RF04, RF05).

`preco_local` permite variação regional sem perder o preço base do catálogo.
`disponivel` controla a oferta por unidade (ex.: cozinha reduzida - RN03).
"""

import uuid
from decimal import Decimal
from sqlalchemy import Boolean, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class CardapioItem(Base):
    __tablename__ = "cardapio_itens"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    unidade_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("unidades.id"))
    produto_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("produtos.id"))
    preco_local: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    disponivel: Mapped[bool] = mapped_column(Boolean, default=True)