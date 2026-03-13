from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import session, execute, ws

app = FastAPI(title="VirtuNode Backend", version="1.0.0")

# CORS — allow Windows frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(session.router)
app.include_router(execute.router)
app.include_router(ws.router)

@app.get("/")
def root():
    return {"status": "VirtuNode backend running"}

@app.get("/health")
def health():
    return {"status": "ok"}
