from fastapi import APIRouter, Depends, HTTPException
from psycopg.errors import UniqueViolation

from app.schemas import MetaCriar, MetaResposta, MetaArquivamento
from app.security import get_current_user
from app.services.metas import criar_meta, listar_metas, atualizar_arquivamento

router = APIRouter(prefix="/metas", tags=["metas"])


@router.post("", response_model=MetaResposta)
def criar_nova_meta(dados: MetaCriar, usuario=Depends(get_current_user)):
    try:
        return criar_meta(
            usuario["id"], dados.tipo, dados.nome, dados.materia,
            dados.minutos_meta, dados.data_inicio, dados.data_fim
        )
    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="Já existe uma meta com esses mesmos dados.",
        )


@router.get("", response_model=list[MetaResposta])
def listar_todas_metas(usuario=Depends(get_current_user)):
    return listar_metas(usuario["id"])


@router.patch("/{meta_id}/arquivamento")
def alterar_arquivamento(
    meta_id: int,
    dados: MetaArquivamento,
    usuario=Depends(get_current_user),
):
    atualizada = atualizar_arquivamento(
        usuario["id"], meta_id, dados.arquivada
    )
    if not atualizada:
        raise HTTPException(status_code=404, detail="Meta não encontrada.")

    return {"mensagem": "Arquivamento atualizado com sucesso."}
