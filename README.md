# Detetive da Mentira

Brincadeira virtual de interrogatório criminal com **Inteligência Artificial**. O jogador assume o papel de detetive, questiona um suspeito controlado por LLM e deve descobrir se ele mente — apresentando uma acusação final avaliada por um agente juiz.

## Funcionalidades

- **3 casos criminais** com dificuldades variadas (Fácil, Médio, Difícil)
- **Agente Suspeito (LLM)**: interpreta o personagem, mente ou diz a verdade conforme o roteiro
- **Agente Juiz (LLM)**: avalia a acusação final e revela a solução
- **Persistência SQLite**: salva sessões, mensagens e anotações
- **Interface web** com tema noir de detetive
- **Suporte OpenAI** ou **Ollama** (modelo local)

## Arquitetura

```
workshop/
├── backend/
│   ├── main.py           # FastAPI app
│   ├── config.py         # Configurações (.env)
│   ├── database.py       # SQLite (sessões, mensagens)
│   ├── agents/llm.py     # Agentes Suspeito e Juiz
│   ├── cases/data.py     # Casos e roteiros
│   └── routes/game.py    # API REST
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── data/                 # Banco SQLite (gerado automaticamente)
├── requirements.txt
└── .env.example
```

## Requisitos

- Python 3.11+
- Chave da API OpenAI **ou** Ollama instalado localmente

## Instalação

```bash
# 1. Clone ou entre na pasta do projeto
cd workshop

# 2. Crie ambiente virtual
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Instale dependências
pip install -r requirements.txt

# 4. Configure variáveis de ambiente
copy .env.example .env
# Edite .env com sua OPENAI_API_KEY
```

## Executar

```bash
# Na raiz do projeto (workshop/)
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Acesse: **http://localhost:8000**

## Configuração LLM

O projeto detecta automaticamente o provedor pela ordem de prioridade:

1. **Groq** (`GROQ_API_KEY`) — padrão do bot Telegram
2. **OpenRouter** (`OPENROUTER_API_KEY`) — fallback
3. **OpenAI** (`OPENAI_API_KEY`) — opcional
4. **Ollama** — se nenhuma chave estiver configurada

### Groq (configurado via .env do bot Telegram)

```env
GROQ_API_KEY=sua-chave
GROQ_MODEL=llama-3.3-70b-versatile
```

### OpenRouter (fallback)

```env
OPENROUTER_API_KEY=sua-chave
OPENROUTER_MODEL=google/gemini-2.5-flash:free
```

### Ollama (local, último recurso)

Deixe todas as chaves vazias e configure:

```env
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_MODEL=llama3.2
```

## Como jogar

1. Escolha um caso no arquivo
2. Leia o briefing e perfil do suspeito
3. Inicie o interrogatório e faça perguntas ao suspeito (IA)
4. Anote inconsistências no painel lateral
5. Quando estiver pronto, clique em **Fazer Acusação Final**
6. O **Juiz IA** avalia sua dedução e revela a solução

## API Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/health` | Status e provedor LLM |
| GET | `/api/cases` | Lista casos |
| GET | `/api/cases/{id}` | Detalhes do caso |
| POST | `/api/sessions` | Inicia sessão |
| POST | `/api/sessions/{id}/chat` | Envia pergunta ao suspeito |
| PUT | `/api/sessions/{id}/notes` | Salva anotações |
| POST | `/api/sessions/{id}/verdict` | Submete acusação final |
| GET | `/api/sessions/{id}/hints` | Dicas progressivas |

## Tecnologias

- **FastAPI** — backend e API REST
- **OpenAI SDK** — integração com LLM (OpenAI / Ollama)
- **SQLite + aiosqlite** — persistência
- **HTML/CSS/JS** — frontend

## Casos disponíveis

| Caso | Suspeito | Real |
|------|----------|------|
| O Relógio de Ouro | Carlos (assistente) | Culpado |
| A Pintura Desaparecida | Helena (curadora) | Inocente |
| A Fórmula Roubada | Dra. Marina (pesquisadora) | Culpada |
