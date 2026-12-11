set windows-powershell
instalar:
  uv --directory backend sync

formatear:
  uv --directory backend run ruff format
  uv --directory backend run ruff check --fix

levantar:
  uv --directory backend run uvicorn syncthemes.api.main:app --reload --host 127.0.0.1 --port 8000

