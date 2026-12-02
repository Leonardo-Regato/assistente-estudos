from fastapi import APIRouter, HTTPException
from psycopg.errors import UniqueViolation
from app.services.metas import criar_meta, listar_metas
from app.schemas import MetaCriar, MetaResposta

router = APIRouter(prefix="/metas", tags=["metas"])

@router.post("", response_model=MetaResposta, responses={409: {"description": "Já existe uma meta com esses mesmos dados."}})
def criar_nova_meta(dados: MetaCriar):
    try:
        nova_meta = criar_meta(dados.tipo, dados.materia, dados.minutos_meta, dados.data_inicio, dados.data_fim)
    except UniqueViolation:
        raise HTTPException(status_code=409, detail="Já existe uma meta com esses mesmos dados.")
    return nova_meta

@router.get("", response_model=list[MetaResposta])
def listar_todas_metas():
    return listar_metas()