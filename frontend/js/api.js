
const API_URL = "http://localhost:8000";

async function requisicao(endpoint, opcoes = {}) {
    const resposta = await fetch(`${API_URL}${endpoint}`, {
        ...opcoes,
        headers: {
            "Content-Type": "application/json",
            ...opcoes.headers
        }
    });

    if (!resposta.ok) {
        const erro = await resposta.json().catch(() => null);

        const mensagem = Array.isArray(erro?.detail)
            ? erro.detail.map((item) => item.msg).join(", ")
            : erro?.detail;

        throw new Error(
            mensagem || `Erro na requisição: ${resposta.status}`
        );
    }

    if (resposta.status === 204) {
        return null;
    }

    return resposta.json();
}

// Estudos
export async function listarEstudos() {
    return requisicao("/estudos");
}

export async function cadastrarEstudo(estudo) {
    return requisicao("/estudos", {
        method: "POST",
        body: JSON.stringify(estudo)
    });
}

// Relatórios
export async function buscarRelatorioMaterias(dias = 7) {
    return requisicao(`/relatorios/materias?dias=${dias}`);
}

export async function buscarRelatorioDias(dias = 7) {
    return requisicao(`/relatorios/dias?dias=${dias}`);
}

// Metas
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
