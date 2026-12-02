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

(() => {
    const dialogoNoticia = document.getElementById('detalhes-noticia');
    const listaNoticias = document.getElementById('lista-noticias');

    if (dialogoNoticia && listaNoticias) {

        async function crawlerNoticias() {
            try {
                const resposta = await fetch('/api/crawler');
                if (!resposta.ok) throw new Error('Falha na coleta: ' + resposta.status);
            }
            catch (erro) {
                console.error('Erro ao acessar api crawler: ' + erro);
            }
        }


        let noticias = JSON.parse(document.getElementById('noticias-iniciais').textContent);

        function inserirTextoComQuebras(elemento, texto) {
            elemento.replaceChildren();
            (texto || '').split(/(<br\s*\/?>)/gi).forEach((parte) => {
                if (/^<br\s*\/?>$/i.test(parte)) {
                    elemento.appendChild(document.createElement('br'));
                } else {
                    elemento.appendChild(document.createTextNode(parte));
                }
            });
        }

        function renderizarNoticias() {
            if (noticias.length === 0) {
                listaNoticias.textContent = 'Nenhuma notícia disponível. Volte em instantes';
                return;
            }

            // Limpa o conteúdo inicial.
            listaNoticias.replaceChildren();

            // Cria um card para cada notícia recebida.
            noticias.forEach((noticia) => {

                const coluna = document.createElement('div');

                const card = document.createElement('article');
                card.className = 'card noticia-card';
                card.id = 'noticia-' + noticia.id;

                const corpo = document.createElement('div');
                corpo.className = 'card-body';

                const titulo = document.createElement('h3');
                titulo.className = 'card-title';
                titulo.textContent = noticia.titulo;

                const resumo = document.createElement('p');
                resumo.className = 'card-text';

                const textoResumo = (noticia.texto || '').replace(/<br\s*\/?>/gi, ' ');
                resumo.textContent = textoResumo.length > 160
                    ? textoResumo.substring(0, 160) + '...'
                    : textoResumo;

                const botao = document.createElement('button');
                botao.type = 'button';
                botao.className = 'btn btn-primary abrir-noticia';
                botao.textContent = 'Abrir notícia';

                // Guarda o identificador da notícia no botão.
                botao.dataset.id = noticia.id;

                corpo.append(titulo, resumo, botao);
                card.appendChild(corpo);
                coluna.appendChild(card);

                listaNoticias.appendChild(coluna);
            });
        }

        // Abre o diálogo utilizando os dados da notícia selecionada.
        listaNoticias.addEventListener('click', (event) => {

            const botao = event.target.closest('.abrir-noticia');

            if (!botao) return;

            const id = Number(botao.dataset.id);

            const noticia = noticias.find(
                n => Number(n.id) === id
            );

            if (!noticia) return;

            document.getElementById('detalhes-titulo').textContent =
                noticia.titulo;

            inserirTextoComQuebras(
                document.getElementById('detalhes-texto'),
                noticia.texto
            );

            const imagem = document.getElementById('img-noticia');

            if (noticia.imagem_url) {
                imagem.src = noticia.imagem_url;
                imagem.hidden = false;
            } else {
                imagem.removeAttribute('src');
                imagem.hidden = true;
            }

            dialogoNoticia.showModal();
        });

        // Fecha o diálogo pelo botão.
        dialogoNoticia.querySelector('.btn-close')
            .addEventListener('click', () => {
                dialogoNoticia.close();
            });

        // Fecha ao clicar no fundo do diálogo.
        dialogoNoticia.addEventListener('click', (event) => {
            if (event.target === dialogoNoticia) {
                dialogoNoticia.close();
            }
        });

        
        crawlerNoticias(); 

        if (noticias.length){
             renderizarNoticias();
        }
    }

})();
