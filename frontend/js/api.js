const API_URL = "http://localhost:8000";
const TOKEN_KEY = "assistente_access_token";

function obterToken() {
    return localStorage.getItem(TOKEN_KEY);
}

export function salvarSessao(token, usuario) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem("assistente_usuario", JSON.stringify(usuario));
}

export function encerrarSessao() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem("assistente_usuario");
}

async function requisicao(endpoint, opcoes = {}) {
    const token = obterToken();
    const resposta = await fetch(`${API_URL}${endpoint}`, {
        ...opcoes,
        headers: {
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
            ...opcoes.headers
        }
    });

    if (!resposta.ok) {
        const erro = await resposta.json().catch(() => null);
        const mensagem = Array.isArray(erro?.detail)
            ? erro.detail.map((item) => item.msg).join(", ")
            : erro?.detail;
        throw new Error(mensagem || `Erro na requisição: ${resposta.status}`);
    }

    if (resposta.status === 204) return null;
    return resposta.json();
}

export async function cadastrarUsuario(dados) {
    return requisicao("/auth/cadastro", {
        method: "POST",
        body: JSON.stringify(dados)
    });
}

export async function autenticarUsuario(dados) {
    return requisicao("/auth/login", {
        method: "POST",
        body: JSON.stringify(dados)
    });
}

export async function buscarUsuarioAtual() {
    return requisicao("/auth/me");
}

export async function listarEstudos() {
    return requisicao("/estudos");
}

export async function cadastrarEstudo(estudo) {
    return requisicao("/estudos", {
        method: "POST",
        body: JSON.stringify(estudo)
    });
}

export async function buscarRelatorioMaterias(dias = 7) {
    return requisicao(`/relatorios/materias?dias=${dias}`);
}

export async function buscarRelatorioDias(dias = 7) {
    return requisicao(`/relatorios/dias?dias=${dias}`);
}

export async function listarMetas() {
    return requisicao("/metas");
}

export async function cadastrarMeta(meta) {
    return requisicao("/metas", {
        method: "POST",
        body: JSON.stringify(meta)
    });
}

export async function atualizarArquivamentoMeta(metaId, arquivada) {
    return requisicao(`/metas/${metaId}/arquivamento`, {
        method: "PATCH",
        body: JSON.stringify({ arquivada })
    });
}
