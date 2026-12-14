# 🌵 Raízes do Nordeste — API Back-end

API REST desenvolvida em **Python + FastAPI + PostgreSQL** para o estudo de caso da rede de franquias **Raízes do Nordeste**, como parte do Projeto Multidisciplinar (UNINTER).

## 📦 Escopo do MVP

- Autenticação com JWT e controle de acesso por perfis (RBAC)
- Gestão de unidades da rede
- Catálogo de produtos com sazonalidade
- Cardápio por unidade com filtro sazonal dinâmico
- Pedidos multi-canal (APP, TOTEM, BALCAO, PICKUP)
- Pagamento desacoplado com integração via webhook
- Máquina de estados para o ciclo de vida do pedido

## 🏗️ Arquitetura

Organização em módulos de domínio (`auth`, `unidades`, `produtos`, `cardapio`, `pedidos`, `pagamentos`).

Neste MVP, os casos de uso são orquestrados pelos routers do FastAPI diretamente sobre o SQLAlchemy ORM (`models.py` + `schemas.py` Pydantic), mantendo a separação por domínio. A extração de camadas `Service` e `Repository` dedicadas está prevista como evolução arquitetural.

**Tecnologias:**

- ⚡ FastAPI (framework web assíncrono)
- 🐍 Python 3.12
- 🧩 SQLAlchemy 2.x + asyncpg (persistência)
- ✅ Pydantic v2 (validação)
- 🐘 PostgreSQL 16 (banco relacional)
- 🔑 JWT (PyJWT) + Bcrypt (autenticação)
- 🐳 Docker + Docker Compose (ambiente reproduzível)

## 📚 Documentação da API

Com o projeto em execução, acesse:

- Swagger UI: http://localhost:8000/docs
- OpenAPI JSON: http://localhost:8000/openapi.json

## Como executar

### Pré-requisitos

- Docker Desktop

### Passos

```bash
# 1. Clone o repositório
git clone https://github.com/SEU_USUARIO/raizes-do-nordeste-api.git
cd raizes-do-nordeste-api

# 2. Configure as variáveis de ambiente
cp .env.example .env

# 3. Suba os containers
docker compose up --build
```

A API ficará disponível em http://localhost:8000.

## 🪪 Perfis de usuário

| Perfil     | Permissões principais                                   |
| ---------- | ------------------------------------------------------- |
| CLIENTE    | Consultar cardápio, criar pedidos, ver próprios pedidos |
| ATENDENTE  | Registrar pedidos, consultar cardápio                   |
| COZINHEIRO | Atualizar status de pedidos (preparo/pronto)            |
| GERENTE    | Configurar cardápio da unidade, gerenciar status        |
| MATRIZ     | Gerenciar unidades, produtos, auditoria, relatórios     |

## 📂 Estrutura do projeto

```text
app/
├── core/           # config, database, security, dependencies
├── modules/
│   ├── auth/       # usuários, login, JWT
│   ├── unidades/   # lojas da rede
│   ├── produtos/   # catálogo central
│   ├── cardapio/   # produtos por unidade e filtro sazonal
│   ├── pedidos/    # pedidos e máquina de estados
│   └── pagamentos/ # solicitação e webhook de pagamento
docs/
└── diagramas/      # arquivos PlantUML e PNG (casos de uso, classes, DER)
```

## 📊 Diagramas

- [Casos de Uso](docs/diagramas/casos-de-uso.png)
- [Diagrama de Classes](docs/diagramas/classes.png)
- [DER](docs/diagramas/der.png)

## 👤 Autor

- **Nome:** Rafael Alves
- **RU:** 5191069
- **Curso:** CST ANÁLISE E DESENVOLVIMENTO DE SISTEMAS
- **Polo:** Bonsucesso

## 📄 Licença

Projeto acadêmico desenvolvido para o Projeto Multidisciplinar da UNINTER.
