from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, estudos, relatorios, metas

app = FastAPI(title="Assistente de Estudos API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(estudos.router)
app.include_router(relatorios.router)
app.include_router(metas.router)
