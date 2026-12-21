
import {
    listarEstudos,
    cadastrarEstudo,
    buscarRelatorioMaterias,
    buscarRelatorioDias,
    listarMetas,
    cadastrarMeta,
    atualizarArquivamentoMeta,
    cadastrarUsuario,
    autenticarUsuario,
    buscarUsuarioAtual,
    salvarSessao,
    encerrarSessao
} from "./api.js";

import { atualizarGraficos } from "./charts.js";

document.addEventListener("DOMContentLoaded", async () => {
    inicializarInterface();
    inicializarAutenticacao();
    await restaurarSessao();
});

let metasCarregadas = [];


// Autenticação
let modoCadastro = false;

function exibirTelaAutenticacao() {
    document.querySelector("#auth-screen").hidden = false;
    document.querySelector("#app-container").hidden = true;
    if (window.lucide) lucide.createIcons();
}

function exibirAplicacao(usuario) {
    document.querySelector("#auth-screen").hidden = true;
    document.querySelector("#app-container").hidden = false;
    document.querySelector("#account-name").textContent = usuario.nome;
    atualizarDashboard();
}

async function restaurarSessao() {
    try {
        const usuario = await buscarUsuarioAtual();
        exibirAplicacao(usuario);
    } catch {
        encerrarSessao();
        exibirTelaAutenticacao();
    }
}

function inicializarAutenticacao() {
    const formulario = document.querySelector("#auth-form");
    const alternar = document.querySelector("#auth-switch");
    const sair = document.querySelector("#logout-button");

    alternar.addEventListener("click", () => {
        modoCadastro = !modoCadastro;
        document.querySelector("#auth-title").textContent =
            modoCadastro ? "Crie sua conta" : "Entre na sua conta";
        document.querySelector("#auth-description").textContent =
            modoCadastro ? "Cadastre-se para começar a organizar seus estudos." :
            "Acesse seus estudos e acompanhe sua evolução.";
        document.querySelector("#auth-name-group").hidden = !modoCadastro;
        document.querySelector("#auth-name").required = modoCadastro;
        document.querySelector("#auth-password").autocomplete =
            modoCadastro ? "new-password" : "current-password";
        document.querySelector("#auth-submit").textContent =
            modoCadastro ? "Criar conta" : "Entrar";
        alternar.textContent = modoCadastro
            ? "Já tem conta? Entrar"
            : "Ainda não tem conta? Cadastre-se";
        document.querySelector("#auth-error").textContent = "";
    });

    formulario.addEventListener("submit", async (evento) => {
        evento.preventDefault();
        const botao = document.querySelector("#auth-submit");
        const erro = document.querySelector("#auth-error");
        const dados = {
            email: document.querySelector("#auth-email").value.trim(),
            senha: document.querySelector("#auth-password").value
        };
        if (modoCadastro) {
            dados.nome = document.querySelector("#auth-name").value.trim();
        }

        botao.disabled = true;
        erro.textContent = "";
        try {
            const resposta = modoCadastro
                ? await cadastrarUsuario(dados)
                : await autenticarUsuario(dados);
            salvarSessao(resposta.access_token, resposta.usuario);
            formulario.reset();
            exibirAplicacao(resposta.usuario);
        } catch (falha) {
            erro.textContent = falha.message || "Não foi possível autenticar.";
        } finally {
            botao.disabled = false;
        }
    });

    sair.addEventListener("click", () => {
        encerrarSessao();
        exibirTelaAutenticacao();
    });
}
\n// Inicialização
function inicializarInterface() {
    inicializarIcones();
    inicializarTema();
    inicializarModalEstudo();
    inicializarFormularioEstudo();
    inicializarBusca();
    inicializarNavegacao();
    inicializarFiltroPeriodo();
    inicializarModalMeta();
    inicializarFormularioMeta();
    inicializarFiltroMetas();
    inicializarAcoesMetas();
    inicializarAreaArquivadas();
    inicializarCalendarios();
}

function inicializarIcones() {
    if (window.lucide) {
        lucide.createIcons();
    }
}

// Tema
function inicializarTema() {
    const botaoTema = document.querySelector("#theme-toggle");

    if (!botaoTema) return;

    botaoTema.addEventListener("click", () => {
        const temaAtual = document.documentElement.dataset.theme;
        const novoTema = temaAtual === "light" ? "dark" : "light";

        document.documentElement.dataset.theme = novoTema;

        botaoTema.setAttribute("aria-pressed", novoTema === "light");

        botaoTema.innerHTML = `
            <i data-lucide="${novoTema === "light" ? "moon" : "sun"}"></i>
            <span>Alternar tema</span>
        `;

        inicializarIcones();
    });
}

// Modal de estudo
function inicializarModalEstudo() {
    const modal = document.querySelector("#study-modal");
    const botaoAbrir = document.querySelector("#open-study-modal");
    const botaoFechar = document.querySelector("#close-study-modal");
    const botaoCancelar = document.querySelector("#cancel-study");

    if (!modal || !botaoAbrir) return;

    botaoAbrir.addEventListener("click", () => modal.showModal());

    botaoFechar?.addEventListener("click", () => modal.close());
    botaoCancelar?.addEventListener("click", () => modal.close());
}

// Cadastro de estudo
function inicializarFormularioEstudo() {
    const formulario = document.querySelector("#study-form");

    if (!formulario) return;

    formulario.addEventListener("submit", async (evento) => {
        evento.preventDefault();

        const botaoSalvar = formulario.querySelector(
            'button[type="submit"]'
        );

        const estudo = {
            materia: document.querySelector("#subject").value.trim(),
            minutos: Number(document.querySelector("#duration").value),
            data: document.querySelector("#study-date").value || null,
            observacao:
                document.querySelector("#observation").value.trim() || null
        };

        try {
            botaoSalvar.disabled = true;

            await cadastrarEstudo(estudo);

            document.querySelector("#study-modal").close();
            formulario.reset();

            await atualizarDashboard();

            mostrarNotificacao(
                "Sessão de estudo cadastrada com sucesso!",
                "success"
            );

        } catch (erro) {
            console.error("Erro ao cadastrar estudo:", erro);

            mostrarNotificacao(
                erro.message || "Não foi possível cadastrar o estudo.",
                "error"
            );

        } finally {
            botaoSalvar.disabled = false;
        }
    });
}

// Busca no histórico
function inicializarBusca() {
    const campoBusca = document.querySelector("#subject-search");

    if (!campoBusca) return;

    campoBusca.addEventListener("input", aplicarFiltroHistorico);
}

function aplicarFiltroHistorico() {
    const campoBusca = document.querySelector("#subject-search");
    const termo = campoBusca?.value.toLowerCase().trim() || "";

    document.querySelectorAll("#study-history tr").forEach((linha) => {
        linha.hidden = !linha.textContent.toLowerCase().includes(termo);
    });
}

// Navegação
function inicializarNavegacao() {
    const links = document.querySelectorAll(".sidebar-nav .nav-link");
    const dashboard = document.querySelector("#dashboard-content");
    const paginaMetas = document.querySelector("#metas");

    links.forEach((link) => {
        link.addEventListener("click", async (evento) => {
            if (link.classList.contains("disabled")) {
                evento.preventDefault();
                return;
            }

            const destino = link.getAttribute("href");

            if (destino === "#historico") {
                evento.preventDefault();

                exibirPagina("dashboard");

                document.querySelector("#historico")?.scrollIntoView({
                    behavior: "smooth"
                });

                atualizarLinkAtivo(link);
                return;
            }

            if (destino === "#dashboard") {
                evento.preventDefault();

                exibirPagina("dashboard");
                window.scrollTo({ top: 0, behavior: "smooth" });

                atualizarLinkAtivo(link);
                return;
            }

            if (destino === "#metas") {
                evento.preventDefault();

                exibirPagina("metas");
                window.scrollTo({ top: 0, behavior: "smooth" });

                atualizarLinkAtivo(link);
                await atualizarMetas();
            }
        });
    });

    if (dashboard && paginaMetas) {
        exibirPagina("dashboard");
    }
}

function exibirPagina(pagina) {
    const dashboard = document.querySelector("#dashboard-content");
    const paginaMetas = document.querySelector("#metas");

    if (!dashboard || !paginaMetas) return;

    const mostrarMetas = pagina === "metas";

    dashboard.hidden = mostrarMetas;
    paginaMetas.hidden = !mostrarMetas;
}

function atualizarLinkAtivo(linkSelecionado) {
    document.querySelectorAll(".sidebar-nav .nav-link").forEach((link) => {
        link.classList.remove("active");
        link.removeAttribute("aria-current");
    });

    linkSelecionado.classList.add("active");
    linkSelecionado.setAttribute("aria-current", "page");
}

// Filtro de período do dashboard
function inicializarFiltroPeriodo() {
    const filtro = document.querySelector("#period-filter");

    if (!filtro) return;

    filtro.addEventListener("change", atualizarDashboard);
}

// Atualiza dashboard
async function atualizarDashboard() {
    try {
        const filtro = document.querySelector("#period-filter");
        const dias = Number(filtro?.value || 7);

        const [estudos, materias, diasEstudados] = await Promise.all([
            listarEstudos(),
            buscarRelatorioMaterias(dias),
            buscarRelatorioDias(dias)
        ]);

        renderizarHistorico(estudos);
        atualizarIndicadores(estudos, materias, diasEstudados, dias);
        atualizarGraficos(diasEstudados, materias);

    } catch (erro) {
        console.error("Erro ao atualizar dashboard:", erro);

        mostrarNotificacao(
            "Não foi possível carregar os dados do dashboard.",
            "error"
        );
    }
}

// Indicadores do dashboard
function atualizarIndicadores(estudos, materias, diasEstudados, periodo) {
    const dataInicio = calcularDataInicio(periodo);

    const estudosDoPeriodo = estudos.filter((estudo) => {
        return estudo.data >= dataInicio;
    });

    const totalMinutos = diasEstudados.reduce((total, dia) => {
        return total + dia.total_minutos;
    }, 0);

    const materiaPrincipal = materias.reduce((maior, atual) => {
        return atual.total_minutos > (maior?.total_minutos || 0)
            ? atual
            : maior;
    }, null);

    document.querySelector("#total-hours").textContent =
        formatarDuracao(totalMinutos);

    document.querySelector("#total-sessions").textContent =
        estudosDoPeriodo.length;

    document.querySelector("#top-subject").textContent =
        materiaPrincipal?.materia || "—";
}

// Calcula data inicial
function calcularDataInicio(dias) {
    const data = new Date();

    data.setHours(0, 0, 0, 0);
    data.setDate(data.getDate() - (dias - 1));

    const ano = data.getFullYear();
    const mes = String(data.getMonth() + 1).padStart(2, "0");
    const dia = String(data.getDate()).padStart(2, "0");

    return `${ano}-${mes}-${dia}`;
}

// Formata duração
function formatarDuracao(minutos) {
    const horas = Math.floor(minutos / 60);
    const minutosRestantes = minutos % 60;

    return `${horas}h ${minutosRestantes}min`;
}

// Histórico
function renderizarHistorico(estudos) {
    const tabela = document.querySelector("#study-history");

    if (!tabela) return;

    tabela.replaceChildren();

    if (estudos.length === 0) {
        const linha = document.createElement("tr");
        const celula = document.createElement("td");

        celula.colSpan = 4;
        celula.className = "empty-state";
        celula.textContent = "Nenhum estudo cadastrado.";

        linha.appendChild(celula);
        tabela.appendChild(linha);
        return;
    }

    estudos.forEach((estudo) => {
        const linha = document.createElement("tr");

        const valores = [
            formatarData(estudo.data),
            estudo.materia,
            `${estudo.minutos} min`,
            estudo.observacao || "—"
        ];

        valores.forEach((valor) => {
            const celula = document.createElement("td");
            celula.textContent = valor;
            linha.appendChild(celula);
        });

        tabela.appendChild(linha);
    });

    aplicarFiltroHistorico();
}

// Modal de metas
function inicializarModalMeta() {
    const modal = document.querySelector("#goal-modal");
    const botaoAbrir = document.querySelector("#open-goal-modal");
    const botaoFechar = document.querySelector("#close-goal-modal");
    const botaoCancelar = document.querySelector("#cancel-goal");

    if (!modal || !botaoAbrir) return;

    botaoAbrir.addEventListener("click", () => {
        modal.showModal();
        atualizarCamposMeta();
    });

    botaoFechar?.addEventListener("click", () => modal.close());
    botaoCancelar?.addEventListener("click", () => modal.close());

    document.querySelector("#goal-type")?.addEventListener(
        "change",
        atualizarCamposMeta
    );
}

// Alterna os campos conforme o tipo de meta
function atualizarCamposMeta() {
    const tipo = document.querySelector("#goal-type")?.value;

    const grupoNome = document.querySelector("#goal-name-group");
    const campoNome = document.querySelector("#goal-name");

    const grupoMateria = document.querySelector("#goal-subject-group");
    const campoMateria = document.querySelector("#goal-subject");

    if (!grupoNome || !grupoMateria) return;

    const metaGeral = tipo === "geral";
    const metaPorMateria = tipo === "materia";

    grupoNome.hidden = !metaGeral;
    grupoMateria.hidden = !metaPorMateria;

    campoNome.required = metaGeral;
    campoMateria.required = metaPorMateria;

    if (!metaGeral) {
        campoNome.value = "";
    }

    if (!metaPorMateria) {
        campoMateria.value = "";
    }
}

// Cadastro de metas
function inicializarFormularioMeta() {
    const formulario = document.querySelector("#goal-form");

    if (!formulario) return;

    formulario.addEventListener("submit", async (evento) => {
        evento.preventDefault();

        const botaoSalvar = document.querySelector("#save-goal");

        const tipo = document.querySelector("#goal-type").value;

        const nome = document.querySelector("#goal-name").value.trim();
        const materia = document.querySelector("#goal-subject").value.trim();

        const meta = {
            tipo,
            nome: tipo === "geral" ? nome : null,
            materia: tipo === "materia" ? materia : null,
            minutos_meta: Number(
                document.querySelector("#goal-minutes").value
            ),
            data_inicio: document.querySelector("#goal-start").value,
            data_fim: document.querySelector("#goal-end").value
        };

        try {
            botaoSalvar.disabled = true;

            await cadastrarMeta(meta);

            document.querySelector("#goal-modal").close();
            formulario.reset();

            atualizarCamposMeta();

            await atualizarMetas();

            mostrarNotificacao(
                "Meta cadastrada com sucesso!",
                "success"
            );

        } catch (erro) {
            console.error("Erro ao cadastrar meta:", erro);

            mostrarNotificacao(
                erro.message || "Não foi possível cadastrar a meta.",
                "error"
            );

        } finally {
            botaoSalvar.disabled = false;
        }
    });
}

// Filtro das metas ativas
function inicializarFiltroMetas() {
    const filtro = document.querySelector("#goal-filter");

    if (!filtro) return;

    filtro.addEventListener("change", renderizarMetas);
}

// Área de metas arquivadas
function inicializarAreaArquivadas() {
    const botao = document.querySelector("#toggle-archived-goals");
    const lista = document.querySelector("#archived-goals-list");

    if (!botao || !lista) return;

    botao.addEventListener("click", () => {
        lista.hidden = !lista.hidden;

        botao.textContent = lista.hidden
            ? "Mostrar arquivadas"
            : "Ocultar arquivadas";
    });
}

// Ações de arquivamento e restauração
function inicializarAcoesMetas() {
    const listaAtivas = document.querySelector("#goals-list");
    const listaArquivadas = document.querySelector("#archived-goals-list");

    [listaAtivas, listaArquivadas].forEach((lista) => {
        if (!lista) return;

        lista.addEventListener("click", async (evento) => {
            const botao = evento.target.closest("[data-action]");

            if (!botao) return;

            const metaId = Number(botao.dataset.metaId);
            const acao = botao.dataset.action;

            if (!metaId || !["arquivar", "restaurar"].includes(acao)) {
                return;
            }

            const arquivada = acao === "arquivar";

            try {
                botao.disabled = true;

                await atualizarArquivamentoMeta(metaId, arquivada);
                await atualizarMetas();

                mostrarNotificacao(
                    arquivada
                        ? "Meta arquivada com sucesso!"
                        : "Meta restaurada com sucesso!",
                    "success"
                );

            } catch (erro) {
                console.error("Erro ao atualizar arquivamento:", erro);

                mostrarNotificacao(
                    erro.message || "Não foi possível atualizar a meta.",
                    "error"
                );

                botao.disabled = false;
            }
        });
    });
}

// Busca metas na API
async function atualizarMetas() {
    const lista = document.querySelector("#goals-list");
    const listaArquivadas = document.querySelector("#archived-goals-list");

    try {
        if (lista) {
            lista.textContent = "Carregando metas...";
        }

        if (listaArquivadas) {
            listaArquivadas.textContent = "Carregando metas arquivadas...";
        }

        metasCarregadas = await listarMetas();

        atualizarIndicadoresMetas();
        renderizarMetas();
        renderizarMetasArquivadas();

    } catch (erro) {
        console.error("Erro ao carregar metas:", erro);

        if (lista) {
            lista.textContent = "Não foi possível carregar suas metas.";
        }

        mostrarNotificacao(
            "Não foi possível carregar as metas.",
            "error"
        );
    }
}

// Indicadores das metas ativas
function atualizarIndicadoresMetas() {
    const metasAtivas = metasCarregadas.filter(
        (meta) => !meta.arquivada
    );

    const emAndamento = metasAtivas.filter(
        (meta) => meta.status === "em_andamento"
    ).length;

    const concluidas = metasAtivas.filter(
        (meta) => meta.status === "concluida"
    ).length;

    document.querySelector("#total-goals").textContent =
        metasAtivas.length;

    document.querySelector("#active-goals").textContent =
        emAndamento;

    document.querySelector("#completed-goals").textContent =
        concluidas;
}

// Renderiza as metas ativas
function renderizarMetas() {
    const lista = document.querySelector("#goals-list");
    const filtro = document.querySelector("#goal-filter");

    if (!lista) return;

    lista.replaceChildren();

    const metasAtivas = metasCarregadas.filter(
        (meta) => !meta.arquivada
    );

    const statusSelecionado = filtro?.value || "todas";

    const metasFiltradas = statusSelecionado === "todas"
        ? metasAtivas
        : metasAtivas.filter(
            (meta) => meta.status === statusSelecionado
        );

    if (metasFiltradas.length === 0) {
        const mensagem = document.createElement("p");
        mensagem.className = "empty-state";

        if (metasAtivas.length === 0) {
            mensagem.textContent = "Você não possui metas ativas.";
        } else {
            mensagem.textContent =
                "Nenhuma meta encontrada para esse filtro.";
        }

        lista.appendChild(mensagem);
        return;
    }

    metasFiltradas.forEach((meta) => {
        lista.appendChild(criarCardMeta(meta, false));
    });
}

// Renderiza as metas arquivadas
function renderizarMetasArquivadas() {
    const lista = document.querySelector("#archived-goals-list");

    if (!lista) return;

    lista.replaceChildren();

    const metasArquivadas = metasCarregadas.filter(
        (meta) => meta.arquivada
    );

    if (metasArquivadas.length === 0) {
        const mensagem = document.createElement("p");
        mensagem.className = "empty-state";
        mensagem.textContent = "Você ainda não arquivou nenhuma meta.";

        lista.appendChild(mensagem);
        return;
    }

    metasArquivadas.forEach((meta) => {
        lista.appendChild(criarCardMeta(meta, true));
    });
}

// Cria um card de meta
function criarCardMeta(meta, arquivada) {
    const card = document.createElement("article");
    card.className = "goal-card";

    const cabecalho = document.createElement("div");
    cabecalho.className = "goal-card-header";

    const titulo = document.createElement("h3");

    titulo.textContent = meta.tipo === "geral"
        ? meta.nome
        : meta.materia;

    const status = document.createElement("span");
    status.className = `goal-status status-${meta.status}`;
    status.textContent = formatarStatus(meta.status);

    cabecalho.append(titulo, status);

    const tipo = document.createElement("span");
    tipo.className = "goal-type-label";
    tipo.textContent = meta.tipo === "geral"
        ? "Meta geral"
        : "Meta por matéria";

    const descricao = document.createElement("p");
    descricao.className = "goal-description";
    descricao.textContent =
        `${formatarDuracao(meta.progresso_minutos)} de ` +
        `${formatarDuracao(meta.minutos_meta)}`;

    const progresso = document.createElement("div");
    progresso.className = "goal-progress";

    const barra = document.createElement("div");
    barra.className = "goal-progress-bar";

    const preenchimento = document.createElement("div");
    preenchimento.className = "goal-progress-fill";

    const percentual = Math.max(0, Number(meta.percentual) || 0);

    preenchimento.style.width = `${Math.min(percentual, 100)}%`;

    barra.appendChild(preenchimento);

    const percentualTexto = document.createElement("span");
    percentualTexto.className = "goal-percentage";
    percentualTexto.textContent = `${percentual.toFixed(1)}%`;

    progresso.append(barra, percentualTexto);

    const datas = document.createElement("p");
    datas.className = "goal-dates";
    datas.textContent =
        `${formatarData(meta.data_inicio)} até ` +
        `${formatarData(meta.data_fim)}`;

    const botaoAcao = document.createElement("button");
    botaoAcao.type = "button";
    botaoAcao.className = "btn-secondary goal-action-button";

    botaoAcao.dataset.metaId = meta.id;
    botaoAcao.dataset.action = arquivada ? "restaurar" : "arquivar";

    botaoAcao.textContent = arquivada
        ? "Restaurar meta"
        : "Arquivar meta";

    card.append(
        cabecalho,
        tipo,
        descricao,
        progresso,
        datas,
        botaoAcao
    );

    return card;
}

// Traduz status
function formatarStatus(status) {
    const nomes = {
        em_andamento: "Em andamento",
        concluida: "Concluída",
        vencida: "Vencida"
    };

    return nomes[status] || status;
}

// Formata data
function formatarData(data) {
    if (!data) return "—";

    const [ano, mes, dia] = String(data).split("-");
    return `${dia}/${mes}/${ano}`;
}

// Abre o seletor de datas quando possível
function inicializarCalendarios() {
    document.querySelectorAll('input[type="date"]').forEach((campo) => {
        campo.addEventListener("click", () => {
            if (typeof campo.showPicker === "function") {
                try {
                    campo.showPicker();
                } catch {
                    // O navegador mantém o comportamento nativo.
                }
            }
        });
    });
}

// Notificações
function mostrarNotificacao(mensagem, tipo = "info") {
    const container = document.querySelector("#notification-container");

    if (!container) return;

    const notificacao = document.createElement("div");

    notificacao.className = `notification notification-${tipo}`;
    notificacao.textContent = mensagem;

    container.appendChild(notificacao);

    setTimeout(() => notificacao.remove(), 3500);
}
