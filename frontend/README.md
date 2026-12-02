# Frontend: onde editar

Cada template em `templates/paginas/` carrega seu próprio CSS e JavaScript.

| Página | CSS | JavaScript |
| --- | --- | --- |
| Inicial | `css/inicio.css` | `js/inicio.js` |
| Notícias | `css/noticias.css` | `js/noticias.js` |
| Elenco | `css/elenco.css` | `js/elenco.js` |
| Detalhe da atleta | `css/detalhe_atleta.css` | `js/detalhe_atleta.js` |
| Jogos | `css/proximos_jogos.css` | `js/proximos_jogos.js` |
| História | `css/historia.css` | `js/historia.js` |
| Login e conta | `css/login.css` | `js/login.js` |
| Editor de cards | `css/editor-card.css` | `js/editor-card.js` |

Os estilos e comportamentos de menu e rodapé foram copiados para cada página.
Alterações comuns precisam ser aplicadas em cada arquivo. Não há CSS ou JS global.
A ordem dos estilos anteriores foi preservada para manter a aparência.

`templates/base.html` mantém apenas a estrutura HTML e os blocos que cada página
preenche. Menu e rodapé HTML continuam em `templates/componentes/`.

O editor utiliza também `js/enquadramento.js` e `js/pose-worker.js`, carregados
sob demanda para o enquadramento da foto; esses módulos são exclusivos do editor.

Para executar, na raiz do projeto:

```powershell
.\venv\Scripts\python.exe -m backend.app
```

Abra http://127.0.0.1:5000. A agenda lê `database/jogos_selecao_feminina.json`.
