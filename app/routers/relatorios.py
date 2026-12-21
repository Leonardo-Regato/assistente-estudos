from fastapi import APIRouter, Depends, Query

from app.schemas import TotalMateria, TotalDia
from app.security import get_current_user
from app.services.estudos import total_por_dia, total_por_materia

router = APIRouter(prefix="/relatorios", tags=["relatórios"])


@router.get("/materias", response_model=list[TotalMateria])
def por_materia(
    dias: int = Query(default=7, ge=1),
    usuario=Depends(get_current_user),
):
    linhas = total_por_materia(usuario["id"], dias)
    return [
        TotalMateria(materia=linha[0], total_minutos=linha[1])
        for linha in linhas
    ]


@router.get("/dias", response_model=list[TotalDia])
def por_dia(
    dias: int = Query(default=7, ge=1),
    usuario=Depends(get_current_user),
):
    linhas = total_por_dia(usuario["id"], dias)
    return [
        TotalDia(data=linha[0], total_minutos=linha[1])
        for linha in linhas
    ]
