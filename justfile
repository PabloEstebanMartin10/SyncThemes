set windows-powershell

#sincroniza front y back
instalar:
  uv --directory backend sync
  npm --prefix frontend install

#da formato al back
formatear:
  uv --directory backend run ruff format
  uv --directory backend run ruff check --fix

#levanta el back
levantar:
  uv --directory backend run uvicorn syncthemes.api.main:app --reload --host 127.0.0.1 --port 8000

#levanta el front
levantar-web:
  npm --prefix frontend run dev

#revisa errores front ESLint
revisar-web:
  npm --prefix frontend run lint

#ejecuta pytest
probar:
  uv --directory backend run pytest

#ejecuta test frontend
probar-web:
  npm --prefix frontend run test

#migra la base de datos
migrar:
  uv --directory backend run python -m syncthemes.adapters.persistence.migraciones
