from fastapi import FastAPI
from fastapi.responses import JSONResponse
import os


VERSION = os.getenv("version", "0.0.01")

app = FastAPI()

@app.get("/health")
def health():
    return JSONResponse({"status":200, "version":VERSION})

