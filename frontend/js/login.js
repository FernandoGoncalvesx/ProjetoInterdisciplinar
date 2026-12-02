// Recursos independentes desta página.
// INICIAR RECURSOS DA PÁGINA
iniciarMenu();

document.querySelectorAll('[data-ano]').forEach(elemento => {
    elemento.textContent = new Date().getFullYear();
});

function iniciarMenu() {
    const botao = document.querySelector('.menu-botao');
    const menu = document.querySelector('.menu');
    if (!botao || !menu) return;
    document.documentElement.classList.add('js');

    function abrirMenu(aberto) {
        menu.classList.toggle('aberto', aberto);
        botao.setAttribute('aria-expanded', String(aberto));
        botao.querySelector('.menu-rotulo').textContent = aberto ? 'Fechar' : 'Menu';
    }
    botao.addEventListener('click', () => abrirMenu(!menu.classList.contains('aberto')));
    document.addEventListener('keydown', evento => {
        if (evento.key === 'Escape' && menu.classList.contains('aberto')) {
            abrirMenu(false);
            botao.focus();
        }
    });
    document.addEventListener('click', evento => {
        if (!evento.target.closest('.barra-navegacao')) abrirMenu(false);
    });
    window.matchMedia('(max-width: 1100px)').addEventListener('change', () => abrirMenu(false));
}

// INFORMAÇÕES DO RODAPÉ
document.querySelectorAll('[data-abrir-dialogo]').forEach(botao => {
    const dialogo = document.getElementById(botao.dataset.abrirDialogo);
    botao.addEventListener('click', () => dialogo.showModal());
    dialogo.querySelector('[data-fechar-dialogo]').addEventListener('click', () => dialogo.close());
    dialogo.addEventListener('click', evento => {
        if (evento.target === dialogo) {
            const r = dialogo.getBoundingClientRect();
            if (evento.clientX < r.left || evento.clientX > r.right || evento.clientY < r.top || evento.clientY > r.bottom) dialogo.close();
        }
    });
});

const alternarSenha = document.getElementById("alternar-senha");
const campoSenha = document.getElementById("senha");

if (alternarSenha && campoSenha) {
    alternarSenha.hidden = false;
    alternarSenha.addEventListener("click", () => {
        const mostrar = campoSenha.type === "password";
        campoSenha.type = mostrar ? "text" : "password";
        alternarSenha.textContent = mostrar ? "Ocultar senha" : "Mostrar senha";
        alternarSenha.setAttribute("aria-pressed", String(mostrar));
    });
}

const cadastro = document.getElementById("cadastro-form");
const campoCadastroSenha = document.getElementById("cadastro-senha");
const campoConfirmacao = document.getElementById("cadastro-confirmacao");
const alternarCadastroSenha = document.getElementById("alternar-cadastro-senha");
const statusCadastro = document.getElementById("cadastro-status");

if (alternarCadastroSenha && campoCadastroSenha && campoConfirmacao) {
    alternarCadastroSenha.hidden = false;
    alternarCadastroSenha.addEventListener("click", () => {
        const mostrar = campoCadastroSenha.type === "password";
        campoCadastroSenha.type = mostrar ? "text" : "password";
        campoConfirmacao.type = mostrar ? "text" : "password";
        alternarCadastroSenha.textContent = mostrar ? "Ocultar senhas" : "Mostrar senhas";
        alternarCadastroSenha.setAttribute("aria-pressed", String(mostrar));
    });
}

if (cadastro && campoCadastroSenha && campoConfirmacao && statusCadastro) {
    cadastro.addEventListener("submit", (evento) => {
        if (campoCadastroSenha.value !== campoConfirmacao.value) {
            evento.preventDefault();
            statusCadastro.textContent = "As duas senhas precisam ser iguais.";
            campoConfirmacao.setAttribute('aria-invalid', 'true');
            campoConfirmacao.focus();
        }
    });

    function validarConfirmacao() {
        const invalido = Boolean(campoConfirmacao.value && campoCadastroSenha.value !== campoConfirmacao.value);
        campoConfirmacao.setAttribute('aria-invalid', String(invalido));
        statusCadastro.textContent = invalido ? 'As duas senhas precisam ser iguais.' : '';
    }
    [campoCadastroSenha, campoConfirmacao].forEach(campo => campo.addEventListener('input', validarConfirmacao));
}
