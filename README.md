# API de Acompanhamento de Treinos (Personal Trainer com IA)

Esta é uma API desenvolvida em **FastAPI** voltada para o acompanhamento e gerenciamento de treinos de atletas. Ela integra banco de dados relacional e inteligência artificial para permitir a geração de treinos 100% personalizados baseados nas características físicas e objetivos individuais de cada atleta.

## 🚀 O que o projeto faz?

- **Gestão de Atletas**: Cadastro, listagem e detalhamento de dados físicos de atletas (idade, peso, altura, objetivo principal).
- **Gestão de Treinos**: Cadastro manual de treinos e listagem dos treinos associados a cada atleta.
- **Integração com Múltiplas IAs**: Geração automática de rotinas de exercícios personalizadas utilizando modelos de linguagem (LLMs).
  - Suporta os provedores: **Google Gemini**, **OpenAI (ChatGPT)**, **Groq** (Llama) e **Alibaba Cloud** (Qwen).
- **Banco de Dados Relacionado**: Persistência de dados locais através do **SQLite** com **SQLAlchemy** (ORM).
- **Gerenciamento Moderno**: Utiliza o **uv** para gerenciar pacotes, dependências e ambientes virtuais de forma ultrarrápida.

---

## 🛠️ Tecnologias Utilizadas

- **FastAPI** — Framework web assíncrono para construção de APIs.
- **SQLAlchemy** — ORM para mapeamento objeto-relacional.
- **Pydantic v2** — Validação e tipagem de dados.
- **Uvicorn** — Servidor web ASGI.
- **Google Generative AI SDK** & **OpenAI SDK** — Integração com as APIs de inteligência artificial.
- **Python-dotenv** — Gerenciamento de variáveis de ambiente.
- **UV** — Gerenciador de pacotes rápido escrito em Rust.

---

## 📋 Pré-requisitos

Antes de rodar o projeto, você precisa ter instalado na sua máquina:
1. **Python** (versão `>= 3.12`)
2. **UV** (Gerenciador de dependências do Python). Caso não tenha o `uv` instalado, pode instalar via:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh

---

## 🔧 Como rodar o projeto

#### 1. Configurar as variáveis de ambiente
Crie um arquivo chamado .env na raiz do projeto (no mesmo nível do arquivo pyproject.toml) e adicione as suas chaves de API dos provedores de IA que deseja utilizar:

```env
GEMINI_API_KEY=sua_chave_do_gemini
OPENAI_API_KEY=sua_chave_da_openai
GROQ_API_KEY=sua_chave_do_groq
QWEN_API_KEY=sua_chave_do_qwen
```

#### 2. Instalar dependências e preparar o ambiente
Com o uv, você não precisa criar o ambiente virtual manualmente. Basta rodar o comando abaixo para que ele configure tudo:

```bash
uv sync
```

#### 3. Iniciar o servidor de desenvolvimento

```bash
uv run uvicorn main:app --reload

```
Ao rodar pela primeira vez será criado um arquivo "app/database.db" que armazenará os dados localmente. 

## 📖 Documentação da API (Swagger)
O FastAPI gera automaticamente a documentação interativa das rotas. Com o servidor rodando, abra o seu navegador e acesse:

- Swagger UI (Recomendado): http://127.0.0.1:8000/docs
- ReDoc (Documentação estática): http://127.0.0.1:8000/redoc