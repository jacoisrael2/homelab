from fastapi import FastAPI

app = FastAPI(title="Travel Budget API", version="1.0.0")


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
