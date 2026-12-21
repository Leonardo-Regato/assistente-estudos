from datetime import date
from pydantic import BaseModel, Field, field_validator, model_validator


class CadastroUsuario(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    senha: str = Field(min_length=8, max_length=128)

    @field_validator("nome")
    @classmethod
    def normalizar_nome(cls, valor):
        valor = " ".join(valor.split())
        if not valor:
            raise ValueError("Informe seu nome.")
        return valor

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, valor):
        valor = valor.strip().lower()
        if "@" not in valor or valor.startswith("@") or valor.endswith("@"):
            raise ValueError("Informe um e-mail válido.")
        return valor


class LoginUsuario(BaseModel):
    email: str
    senha: str

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, valor):
        return valor.strip().lower()


class UsuarioResposta(BaseModel):
    id: int
    nome: str
    email: str


class TokenResposta(BaseModel):
    access_token: str
    token_type: str
    usuario: UsuarioResposta


class EstudoCriar(BaseModel):
    materia: str
    minutos: int = Field(gt=0)
    data: date | None = None
    observacao: str | None = None

    @field_validator("observacao")
    @classmethod
    def observacao_vazia_vira_none(cls, valor):
        if valor is not None:
            valor = valor.strip()
            if valor == "":
                return None
        return valor

    @field_validator("materia")
    @classmethod
    def padroniza_materia(cls, valor):
        valor = " ".join(valor.split())
        if valor == "":
            raise ValueError("A matéria está vazia")
        return valor


class EstudoResposta(BaseModel):
    id: int
    materia: str
    minutos: int
    data: date
    observacao: str | None = None


class TotalMateria(BaseModel):
    materia: str
    total_minutos: int


class TotalDia(BaseModel):
    data: date
    total_minutos: int


class MetaCriar(BaseModel):
    tipo: str
    nome: str | None = None
    materia: str | None = None
    minutos_meta: int = Field(gt=0)
    data_inicio: date
    data_fim: date

    @field_validator("tipo")
    @classmethod
    def padroniza_tipo(cls, valor):
        valor = valor.strip().lower()
        if valor not in ("geral", "materia"):
            raise ValueError("O tipo não é válido.")
        return valor

    @field_validator("nome")
    @classmethod
    def padroniza_nome(cls, valor):
        if valor is not None:
            valor = " ".join(valor.split())
            if valor == "":
                return None
        return valor

    @field_validator("materia")
    @classmethod
    def padroniza_materia_meta(cls, valor):
        if valor is not None:
            valor = " ".join(valor.split())
            if valor == "":
                raise ValueError("A matéria está vazia")
        return valor

    @model_validator(mode="after")
    def valida_tipo_materia(self):
        if self.tipo == "geral":
            if self.materia is not None:
                raise ValueError("Uma meta geral não deve possuir matéria.")
            if self.nome is None:
                raise ValueError("Uma meta geral precisa informar um nome.")
        if self.tipo == "materia":
            if self.materia is None:
                raise ValueError("Uma meta por matéria precisa informar a matéria.")
            if self.nome is not None:
                raise ValueError("Uma meta por matéria não deve possuir nome personalizado.")
        if self.data_fim < self.data_inicio:
            raise ValueError("A data final não pode ser anterior à data inicial.")
        return self


class MetaResposta(BaseModel):
    id: int
    tipo: str
    nome: str | None = None
    materia: str | None = None
    minutos_meta: int
    data_inicio: date
    data_fim: date
    progresso_minutos: int = Field(ge=0)
    percentual: float
    status: str
    arquivada: bool


class MetaArquivamento(BaseModel):
    arquivada: bool
