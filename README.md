# Life OS Core

Central modular kernel for a personal "life operating system".

## What is included

- Universal ingest pipeline (`text`, `image/video/audio refs`, metadata).
- Intent routing and module registry.
- Reusable modules (`events`, `finance`, `knowledge`, `fallback`).
- Routing rules stored in external JSON (`src/life_os/services/routing_rules.json`).
- Durable storage in SQL (inputs, decisions, module outputs, chunks).
- Local vector index for RAG bootstrapping.
- Agent endpoint that answers from indexed personal memory.
- Telegram webhook adapter for channel-first capture.

## Architecture

1. **Input layer** (`/v1/ingest`) normalizes any incoming payload into an envelope.
2. **Routing layer** classifies intent and selects a processing module.
3. **Module layer** returns structured output, tags, and planned actions.
4. **Storage layer** persists canonical records in SQL.
5. **Semantic layer** chunks data and indexes it into the vector store.
6. **Agent layer** retrieves evidence and builds answers (`/v1/agent/query`).

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
cp .env.example .env
uvicorn life_os.main:app --reload
```

Open:

- Swagger UI: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

## Example request

```bash
curl -X POST http://127.0.0.1:8000/v1/ingest \
  -H 'Content-Type: application/json' \
  -d '{
    "source": "telegram",
    "text": "В пятницу встреча в 19:00 в центре",
    "artifacts": []
  }'
```

## Telegram webhook (local)

```bash
curl -X POST http://127.0.0.1:8000/v1/channels/telegram/webhook \
  -H 'Content-Type: application/json' \
  -d '{
    "update_id": 1,
    "message": {
      "message_id": 10,
      "date": 1710000000,
      "chat": {"id": 111, "type": "private"},
      "from": {"id": 222, "is_bot": false, "language_code": "ru"},
      "text": "Встреча в пятницу в 19:00"
    }
  }'
```

## Project tree

```text
src/life_os/
  api/            # HTTP schemas + routes
  channels/       # ingress adapters (Telegram now, others later)
  core/           # config, container, logging
  domain/         # pure contracts and models
  modules/        # pluggable business modules
  services/       # orchestration and RAG services
  infra/          # db + vector implementations
tests/
```

## Next step (planned)

- Replace keyword classifier with LLM classifier.
- Add OCR/ASR/video extraction workers.
- Move local vector index to pgvector/Qdrant.
- Add tool-enabled agent policies and module generation pipeline.
