
import {
    listarEstudos,
    cadastrarEstudo,
    buscarRelatorioMaterias,
    buscarRelatorioDias,
    listarMetas,
    cadastrarMeta
} from "./api.js";

import { atualizarGraficos } from "./charts.js";

document.addEventListener("DOMContentLoaded", () => {
    inicializarInterface();
    atualizarDashboard();
});

let estudosCarregados = [];
let metasCarregadas = [];

// Inicialização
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

        estudosCarregados = estudos;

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

    const tipoMeta = document.querySelector("#goal-type");
    const grupoMateria = document.querySelector("#goal-subject-group");
    const campoMateria = document.querySelector("#goal-subject");

    if (!modal || !botaoAbrir) return;

    botaoAbrir.addEventListener("click", () => {
        modal.showModal();
    });

    botaoFechar?.addEventListener("click", () => modal.close());
    botaoCancelar?.addEventListener("click", () => modal.close());

    tipoMeta?.addEventListener("change", () => {
        const metaPorMateria = tipoMeta.value === "materia";

        grupoMateria.hidden = !metaPorMateria;
        campoMateria.required = metaPorMateria;

        if (!metaPorMateria) {
            campoMateria.value = "";
        }
    });
}

// Cadastro de metas
function inicializarFormularioMeta() {
    const formulario = document.querySelector("#goal-form");

    if (!formulario) return;

    formulario.addEventListener("submit", async (evento) => {
        evento.preventDefault();

        const botaoSalvar = document.querySelector("#save-goal");

        const tipo = document.querySelector("#goal-type").value;
        const materia = document.querySelector("#goal-subject").value.trim();

        const meta = {
            tipo,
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

            const grupoMateria = document.querySelector("#goal-subject-group");
            grupoMateria.hidden = true;

            document.querySelector("#goal-subject").required = false;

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

// Filtro das metas
function inicializarFiltroMetas() {
    const filtro = document.querySelector("#goal-filter");

    if (!filtro) return;

    filtro.addEventListener("change", () => {
        renderizarMetas(metasCarregadas);
    });
}

// Busca metas na API
async function atualizarMetas() {
    const lista = document.querySelector("#goals-list");

    try {
        if (lista) {
            lista.textContent = "Carregando metas...";
        }

        metasCarregadas = await listarMetas();

        atualizarIndicadoresMetas(metasCarregadas);
        renderizarMetas(metasCarregadas);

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

// Indicadores das metas
function atualizarIndicadoresMetas(metas) {
    const total = metas.length;

    const emAndamento = metas.filter(
        (meta) => meta.status === "em_andamento"
    ).length;

    const concluidas = metas.filter(
        (meta) => meta.status === "concluida"
    ).length;

    document.querySelector("#total-goals").textContent = total;
    document.querySelector("#active-goals").textContent = emAndamento;
    document.querySelector("#completed-goals").textContent = concluidas;
}

// Renderiza as metas
function renderizarMetas(metas) {
    const lista = document.querySelector("#goals-list");
    const filtro = document.querySelector("#goal-filter");

    if (!lista) return;

    lista.replaceChildren();

    const statusSelecionado = filtro?.value || "todas";

    const metasFiltradas = statusSelecionado === "todas"
        ? metas
        : metas.filter((meta) => meta.status === statusSelecionado);

    if (metasFiltradas.length === 0) {
        const mensagem = document.createElement("p");
        mensagem.className = "empty-state";
        mensagem.textContent = metas.length === 0
            ? "Você ainda não cadastrou nenhuma meta."
            : "Nenhuma meta encontrada para esse filtro.";

        lista.appendChild(mensagem);
        return;
    }

    metasFiltradas.forEach((meta) => {
        const card = document.createElement("article");
        card.className = "goal-card";

        const cabecalho = document.createElement("div");
        cabecalho.className = "goal-card-header";

        const titulo = document.createElement("h3");
        titulo.textContent = meta.tipo === "geral"
            ? "Meta geral"
            : meta.materia;

        const status = document.createElement("span");
        status.className = `goal-status status-${meta.status}`;
        status.textContent = formatarStatus(meta.status);

        cabecalho.append(titulo, status);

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

        card.append(cabecalho, descricao, progresso, datas);
        lista.appendChild(card);
    });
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
