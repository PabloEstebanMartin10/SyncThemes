instalar:
  uv --directory backend sync

formatear:
  uv --directory backend run ruff format
  uv --directory backend run ruff check --fix

