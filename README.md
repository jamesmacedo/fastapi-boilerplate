# FastAPI Boilerplate

Generic starting point, prepared with AI assistance. It contains no business logic.

## Run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload   # http://127.0.0.1:8000/docs
pytest
```

## Structure

```text
app/
  core/          controller decorators, discovery, config, database, errors
  controllers/   HTTP only; every file here is registered automatically
  services/      business rules and transactions
  schemas/       Pydantic models (API contract)
  models/        SQLAlchemy models (persistence)
```

- A file in `controllers/` without a `@Controller` class stops the app from starting.
- Services raise `NotFoundError` or `ConflictError`; `core/errors.py` maps them to 404 and 409.
- Tables are created on startup. There are no migrations.
