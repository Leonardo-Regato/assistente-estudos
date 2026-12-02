# Assistente de Estudos

API REST desenvolvida em Python com FastAPI e PostgreSQL, acompanhada de uma aplicação web para registrar sessões de estudo, acompanhar hábitos, gerenciar metas e visualizar relatórios de produtividade.

> 🚧 Projeto pessoal em desenvolvimento.

## Sobre o projeto

O Assistente de Estudos nasceu de uma necessidade real: acompanhar quanto tempo dedico aos estudos, organizar minhas sessões por matéria e manter a constância ao longo do tempo.

O projeto está sendo desenvolvido como uma oportunidade de aplicar conhecimentos de desenvolvimento backend, construção de APIs REST, integração com banco de dados e desenvolvimento de interfaces web.

A aplicação possui uma API desenvolvida com FastAPI, integrada ao PostgreSQL, e uma interface web construída com HTML, CSS e JavaScript.

## Funcionalidades

### Dashboard
- Indicadores gerais de produtividade.
- Visualização do tempo de estudo.
- Gráficos de evolução diária.
- Distribuição do tempo estudado por matéria.
- Filtro de relatórios por período.

### Histórico
- Registro de sessões de estudo.
- Listagem dos estudos realizados.
- Busca por matéria.
- Consulta das informações de cada sessão.

### Metas
- Criação de metas gerais de estudo.
- Criação de metas individuais por matéria.
- Definição de período e quantidade de minutos desejada.
- Cálculo automático do progresso com base nos registros de estudo.
- Acompanhamento do percentual de conclusão.
- Identificação de metas em andamento, concluídas ou vencidas.
- Arquivamento e restauração de metas.

### API
- Endpoints REST para gerenciamento dos estudos.
- Endpoints para consulta de relatórios.
- Endpoints para criação e listagem de metas.
- Atualização do estado de arquivamento das metas.
- Validação e normalização de dados com Pydantic.
- Tratamento de registros duplicados.
- Documentação interativa com Swagger.

## Tecnologias utilizadas

### Backend
- **Python** — linguagem principal.
- **FastAPI** — construção da API REST.
- **PostgreSQL** — banco de dados relacional.
- **Psycopg** — conexão e operações com o banco de dados.
- **Pydantic** — validação de dados.
- **Uvicorn** — servidor ASGI.
- **python-dotenv** — gerenciamento de variáveis de ambiente.

### Frontend
- **HTML5**
- **CSS3**
- **JavaScript (ES Modules)**
- **Chart.js** — construção dos gráficos.

### Ferramentas
- Git
- GitHub
- Visual Studio Code
- Swagger UI

## Estrutura do projeto

```text
assistente-estudos/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── schemas.py
│   ├── routers/
│   │   ├── estudos.py
│   │   ├── relatorios.py
│   │   └── metas.py
│   └── services/
│       ├── estudos.py
│       └── metas.py
├── database/
│   └── schema.sql
├── tests/
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── styles.css
│   └── js/
│       ├── api.js
│       ├── app.js
│       └── charts.js
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Roadmap

- [x] Estrutura inicial do projeto.
- [x] Registro e listagem de sessões de estudo.
- [x] Integração com PostgreSQL.
- [x] Construção dos relatórios de produtividade.
- [x] Desenvolvimento do Dashboard.
- [x] Desenvolvimento do Histórico.
- [x] Sistema de metas gerais e por matéria.
- [x] Acompanhamento automático do progresso das metas.
- [x] Arquivamento e restauração de metas.
- [ ] Controle de hábitos e sequência de estudos (streak).
- [ ] Lembretes e notificações automáticas.
- [ ] Integração com Discord (Spider Bot).
- [ ] Resumos de notícias de tecnologia via RSS.
- [ ] Funcionalidades de análise de estudos utilizando IA.
- [ ] Testes, logging, Docker e deploy.

## Como executar

### Pré-requisitos

- Python instalado.
- PostgreSQL instalado e em execução.
- Git instalado.
- Visual Studio Code (opcional, para executar o frontend com Live Server).

### 1. Clone o repositório

```bash
git clone https://github.com/Leonardo-Regato/assistente-estudos.git
cd assistente-estudos
```

### 2. Crie e ative o ambiente virtual

No Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Instale as dependências

```bash
python -m pip install -r requirements.txt
```

### 4. Configure o banco de dados

Crie um banco de dados chamado `assistente_estudos` e execute o script `database/schema.sql`.

### 5. Configure as variáveis de ambiente

Copie o arquivo `.env.example` para `.env` e preencha as configurações de conexão com o PostgreSQL.

### 6. Execute a API

Na raiz do projeto:

```bash
uvicorn app.main:app --reload
```

A documentação interativa da API estará disponível em:

http://127.0.0.1:8000/docs

### 7. Execute o frontend

Abra a pasta `frontend` no Visual Studio Code e utilize a extensão Live Server para iniciar o arquivo `index.html`.

Por padrão, a interface ficará disponível em:

http://127.0.0.1:5500

> A API precisa estar em execução para que o frontend consiga consultar e cadastrar informações.

## Objetivo

O objetivo do projeto é consolidar conhecimentos em desenvolvimento backend com Python, construção de APIs REST, modelagem e manipulação de bancos de dados relacionais e integração entre backend e frontend.

O desenvolvimento acontece de forma incremental, com novas funcionalidades sendo planejadas e implementadas conforme a evolução do projeto e dos conhecimentos adquiridos.

## Autor

**Leonardo Regato**

- [GitHub](https://github.com/Leonardo-Regato)
- [Repositório do projeto](https://github.com/Leonardo-Regato/assistente-estudos)
