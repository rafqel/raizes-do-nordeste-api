# 🌵 Raízes do Nordeste — API Back-end

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/SQLAlchemy-2.x-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white" alt="Pydantic">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/JWT-Bcrypt-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white" alt="JWT">
</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/rafqel/raizes-do-nordeste-api?style=flat-square&color=yellow" alt="Release">
  <img src="https://img.shields.io/github/last-commit/rafqel/raizes-do-nordeste-api?style=flat-square&color=orange" alt="Last Commit">
  <img src="https://img.shields.io/github/repo-size/rafqel/raizes-do-nordeste-api?style=flat-square&color=blueviolet" alt="Repo Size">
  <img src="https://img.shields.io/badge/license-academic-lightgrey?style=flat-square" alt="Licença">
</p>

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
- Contrato OpenAPI: [`docs/openapi.json`](docs/openapi.json)
- Coleção Postman: [`docs/raizes-do-nordeste.postman_collection.json`](docs/raizes-do-nordeste.postman_collection.json)

## Como executar

### Pré-requisitos

- Docker Desktop

### Passos

```bash
# 1. Clone o repositório
git clone https://github.com/rafqel/raizes-do-nordeste-api.git
cd raizes-do-nordeste-api

# 2. Configure as variáveis de ambiente
cp .env.example .env

# 3. Suba os containers
docker compose up --build
```

A API ficará disponível em http://localhost:8000.

## 🔌 Endpoints principais

A documentação completa e interativa fica em `http://localhost:8000/docs` com o projeto rodando. O contrato OpenAPI também está salvo em [`docs/openapi.json`](docs/openapi.json).

| Módulo | Método | Rota | Acesso | Descrição |
|---|---|---|---|---|
| Infra | GET | `/health` | Público | Verifica API e conexão com o banco |
| Auth | POST | `/auth/register` | Público | Cadastra usuário (CLIENTE, MATRIZ etc.) |
| Auth | POST | `/auth/login` | Público | Login via formulário (`x-www-form-urlencoded`), retorna JWT |
| Unidades | POST | `/unidades/` | MATRIZ | Cria unidade |
| Unidades | GET | `/unidades/` | Autenticado | Lista unidades ativas |
| Unidades | GET | `/unidades/{id}` | Autenticado | Detalha uma unidade |
| Unidades | PATCH | `/unidades/{id}` | MATRIZ | Atualiza dados da unidade |
| Produtos | POST | `/produtos/` | MATRIZ | Cria produto (normal ou sazonal) |
| Produtos | GET | `/produtos/` | Autenticado | Lista produtos ativos |
| Cardápio | POST | `/unidades/{id}/cardapio/` | MATRIZ, GERENTE | Vincula produto à loja com preço local |
| Cardápio | GET | `/unidades/{id}/cardapio/` | Autenticado | Consulta cardápio com filtro de sazonalidade |
| Pedidos | POST | `/pedidos/` | CLIENTE, ATENDENTE | Cria pedido multi-canal |
| Pedidos | GET | `/pedidos/` | Autenticado | Lista pedidos (CLIENTE vê só os próprios) |
| Pedidos | GET | `/pedidos/{id}` | Autenticado | Detalha pedido com checagem de dono |
| Pedidos | PATCH | `/pedidos/{id}/status` | COZINHEIRO, GERENTE, MATRIZ | Avança status pela máquina de estados |
| Pagamentos | POST | `/pedidos/{id}/pagamento` | CLIENTE, ATENDENTE | Solicita pagamento ao provedor simulado |
| Pagamentos | POST | `/webhooks/pagamento` | Público (simulado) | Recebe confirmação/recusa do pagamento |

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
raizes-do-nordeste-api/
├── app/
│   ├── core/           # config, database, security, dependencies
│   └── modules/
│       ├── auth/       # usuários, login, JWT
│       ├── unidades/   # lojas da rede
│       ├── produtos/   # catálogo central
│       ├── cardapio/   # produtos por unidade e filtro sazonal
│       ├── pedidos/    # pedidos e máquina de estados
│       └── pagamentos/ # solicitação e webhook de pagamento
├── docs/
│   ├── diagramas/      # arquivos PlantUML e PNG (casos de uso, classes, DER)
│   ├── evidencias/     # prints das execuções no Postman
│   ├── openapi.json    # contrato OpenAPI exportado
│   └── raizes-do-nordeste.postman_collection.json
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
└── README.md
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
