from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas import CadastroUsuario, LoginUsuario, TokenResposta, UsuarioResposta
from app.security import create_access_token, get_current_user
from app.services.usuarios import autenticar_usuario, criar_usuario

router = APIRouter(prefix="/auth", tags=["autenticação"])


@router.post("/cadastro", response_model=TokenResposta, status_code=status.HTTP_201_CREATED)
def cadastrar(dados: CadastroUsuario):
    usuario = criar_usuario(dados.nome, dados.email, dados.senha)

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este e-mail já está cadastrado.",
        )

    return {
        "access_token": create_access_token(usuario["id"]),
        "token_type": "bearer",
        "usuario": usuario,
    }


@router.post("/login", response_model=TokenResposta)
def login(dados: LoginUsuario):
    usuario = autenticar_usuario(dados.email, dados.senha)

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "access_token": create_access_token(usuario["id"]),
        "token_type": "bearer",
        "usuario": usuario,
    }


@router.get("/me", response_model=UsuarioResposta)
def meu_perfil(usuario=Depends(get_current_user)):
    return usuario
