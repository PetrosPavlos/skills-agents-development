from fastapi import FastAPI

app = FastAPI(title="PDF Question-Answering API")


@app.get("/api/health")
def get_health() -> dict[str, str]:
    return {"status": "ok"}
