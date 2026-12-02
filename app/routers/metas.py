from fastapi import APIRouter, HTTPException
from psycopg.errors import UniqueViolation
from app.services.metas import criar_meta, listar_metas, atualizar_arquivamento
from app.schemas import MetaCriar, MetaResposta, MetaArquivamento

router = APIRouter(prefix="/metas", tags=["metas"])

@router.post("", response_model=MetaResposta, responses={409: {"description": "Já existe uma meta com esses mesmos dados."}})
def criar_nova_meta(dados: MetaCriar):
    try:
        nova_meta = criar_meta(dados.tipo, dados.nome, dados.materia, dados.minutos_meta, dados.data_inicio, dados.data_fim)
    except UniqueViolation:
        raise HTTPException(status_code=409, detail="Já existe uma meta com esses mesmos dados.")
    return nova_meta

@router.get("", response_model=list[MetaResposta])
def listar_todas_metas():
    return listar_metas()

@router.patch("/{meta_id}/arquivamento")
def alterar_arquivamento(meta_id: int, dados: MetaArquivamento):
    atualizada = atualizar_arquivamento(
        meta_id,
        dados.arquivada
    )

    if not atualizada:
        raise HTTPException(
            status_code=404,
            detail="Meta não encontrada."
        )

    return {
        "mensagem": "Arquivamento atualizado com sucesso."
    }
