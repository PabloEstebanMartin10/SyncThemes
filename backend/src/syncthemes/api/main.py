from fastapi import FastAPI

app: FastAPI = FastAPI()


@app.get("/api/health")
def read_root():
    return {"status": "Ok"}
