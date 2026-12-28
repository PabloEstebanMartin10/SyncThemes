from contextlib import asynccontextmanager

from fastapi import FastAPI

from syncthemes.adapters.persistence import migraciones


@asynccontextmanager
async def lifespan(app: FastAPI):
    migraciones.migrar_base_real()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/api/health")
def read_root():
    return {"status": "Ok"}
