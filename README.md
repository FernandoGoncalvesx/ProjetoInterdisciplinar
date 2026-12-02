# Portal da Seleção Feminina Brasileira

Portal em Flask organizado em MVC, com autenticação, notícias, elenco, agenda, história e editor de cards. As páginas herdam `base.html`, com menu e rodapé compartilhados em componentes. Jinja2 exibe os dados dos jogos. Cada página possui CSS e JavaScript próprios; não há etapa de build nem dependência de Bootstrap.

## Preparação e execução
Abra o terminal powershell no local que deseja iniciar o projeto, execute o seguinte comando:

```powershell
git clone https://github.com/FernandoGoncalvesx/ProjetoInterdisciplinar.git
cd ProjetoInterdisciplinar
```

Em seguida, siga os passos desse video para instalar e inicar o XAMPP com o MySQL e o Apache: https://www.youtube.com/watch?v=i_ypCik4VX0

Abra o administrador do SQL no XAMPP e importe o arquivo 'schema' da pasta 'Database' do repositório.  

Na raiz do projeto, no PowerShell, crie o ambiente somente se ainda não existir:

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m playwright install chromium
.\venv\Scripts\python.exe -m backend.models.banco
.\venv\Scripts\waitress-serve.exe --host=127.0.0.1 --port=8081 backend.app:app
```

Abra http://127.0.0.1:8081. Não abra os HTMLs diretamente: agora eles são templates renderizados pelo Flask. As URLs existentes, incluindo `/index.html` e `/Telas/historia.html`, continuam disponíveis.

O `requirements.txt` reúne as dependências do portal, da coleta de notícias e do
editor de cards, incluindo Pillow e rembg. O recorte tenta usar GPU quando o
CUDA está disponível no ONNX Runtime e utiliza CPU como alternativa. Para forçar
CPU, configure `REMBG_DEVICE=cpu` antes de iniciar o servidor. O navegador da coleta é instalado separadamente com
`.\venv\Scripts\python.exe -m playwright install chromium`. O modelo de remoção
de fundo é baixado no primeiro recorte e reutilizado em `backend/cache_modelos/`.

Para desenvolvimento local também é possível usar:

```powershell
.\venv\Scripts\python.exe -m backend.app
```

Nesse caso, abra http://127.0.0.1:5000. O modo de depuração fica desativado. Apache e túnel são opcionais.

## Estrutura

| Caminho | Responsabilidade |
| --- | --- |
| `backend/app.py` | Configuração do Flask, registro de controllers e arquivos públicos |
| `backend/controllers/` | Rotas por funcionalidade, validação HTTP e respostas HTML/JSON |
| `backend/models/` | Dados e consultas ao banco, sem dependência de Flask |
| `backend/services/` | Coleta Playwright, uploads e processamento de imagens |
| `backend/models/banco.py` | Conexão compartilhada e diagnóstico do MySQL |
| `backend/uploads/` | Arquivos recebidos, ignorados pelo Git |
| `frontend/templates/paginas/` | Conteúdo específico das páginas |
| `frontend/css/` | Um arquivo de estilos independente por página |
| `frontend/js/` | Menu, rodapé e interação específica de cada página |
| `frontend/assets/` | Logo e ícone do portal |
| `database/schema.sql` | Criação das sete tabelas, sem registros |
| `database/jogos_selecao_feminina.json` | Agenda e histórico exibidos na página de jogos |

O mapa de arquivos e as regras de cada camada estão em [ARQUITETURA.md](ARQUITETURA.md).

## O que está funcionando

- Navegação entre início, notícias, elenco, próximos jogos, história e envio de fotos.
- Menu acessível e responsivo, com botão identificado no celular e ano atualizado.
- Notícias consultadas no MySQL, com coleta da CBF e leitura em modal.
- Login, cadastro, logout e alteração de usuário com sessão e proteção CSRF.
- Upload de até 10 imagens PNG, JPEG, GIF ou WebP, de até 5 MB cada, para `backend/uploads`.

A API recebe `POST /api/upload`, com campo multipart `fotos`. Valida quantidade, tamanho e assinatura do formato antes de gravar. Gera nomes UUID para evitar sobrescritas e remove arquivos do lote caso ocorra falha de gravação. A verificação de assinatura não decodifica a imagem inteira nem substitui moderação. Uploads não têm rota pública de download.

Sucesso retorna status 200 com `mensagem` e `arquivos`. Erros retornam JSON com `mensagem`: 400 para seleção inválida, 413 para requisição acima do limite global e 500 para falha de gravação. O navegador mantém a seleção quando o envio falha.

## Banco de dados

Consulte [database/README.md](database/README.md). O schema preserva usuários, jogadoras, notícias, próximos jogos e suas três tabelas de relacionamento. Não há comandos de exclusão de tabelas ou registros.

Execute `database/schema.sql` no MySQL e verifique a conexão:

```powershell
.\venv\Scripts\python.exe -m backend.models.banco
```

A senha não deve ser versionada. O script SQL cria estruturas ausentes; alterações de colunas existentes precisam de migração própria. Faça backup antes de migrar estruturas.

Para bancos antigos com a estrutura anterior das contas, execute
`.\venv\Scripts\python.exe -m backend.contas migrar` antes do diagnóstico.
O comando `backend.jogos preparar-banco` mantém a estrutura legada de jogos no
MySQL, mas não atualiza a agenda exibida no portal.

## Atualização dos jogos

A página `/Telas/proximos_jogos.html` lê diretamente
`database/jogos_selecao_feminina.json`, sem consultar o MySQL nem uma API externa.
Para cadastrar ou atualizar uma partida, edite a lista no JSON:

```json
{
  "jogo": "Brasil x Japão",
  "data": "2026-12-05",
  "local": "JFE Harenokuni Stadium — Okayama (Japão)",
  "placar": null
}
```

Use datas em `YYYY-MM-DD`, confrontos separados por ` x ` e placares como
`"2 x 1"`. Sem resultado conhecido, use `null`, nunca `"null"`. O Brasil aparece
primeiro no confronto e no placar, independentemente do mando de campo. Não há
horários no arquivo nem atualização automática de placares.

A página separa próximos jogos e histórico, mostrando inicialmente seis jogos
anteriores e permitindo expandir os demais. O arquivo reúne 435 registros de
1986 a 2026, incluindo partidas não oficiais; a versão simplificada não distingue
essas categorias e não garante um histórico completo.

Fontes históricas: [RSSSF Brasil](https://www.rsssfbrasil.com/sel/nationalw.htm),
por Marcelo Leme de Arruda, e
[Mart Jürisoo (martj42)](https://github.com/martj42/womens-international-results).
Partidas recentes foram conferidas com a CBF e a Federação Japonesa.

## Atualização das notícias

A página inicial exibe uma matéria salva no banco, priorizando a data de publicação.
Registros antigos sem data usam a ordem de cadastro como alternativa. O destaque
mostra título, resumo, imagem disponível e link da matéria original.

Ao abrir a página inicial ou Notícias, o navegador solicita a coleta; uma coleta
concluída bloqueia novas buscas por uma hora. A inicial aberta verifica novamente
a cada hora enquanto a aba está visível. Isso não é um agendamento independente:
sem visitas ou abas abertas, use o comando manual abaixo. Falhas preservam o conteúdo
já salvo. A coleta acrescenta as colunas `publicado_em` e `fonte_url` e a tabela
`coleta_noticias_estado` em instalações existentes, sem excluir registros; o usuário
do banco precisa ter permissão para essas alterações na primeira execução.


As notícias são lidas do MySQL em `/Telas/noticias.html` e `/api/noticias`.
O coletor da CBF usa a estrutura atual e salva imagens em `frontend/assets/noticias/`.
Com o banco configurado, execute na raiz os seguintes comandos para fazer a busca manualmente:

```powershell
.\venv\Scripts\python.exe -m backend.services.coleta_noticias
```

Instale antes as dependências de `requirements.txt`. Ao abrir a página, o JavaScript mostra as notícias salvas e chama `/api/crawler`.
A apresentação usa os templates compartilhados, com leitura em diálogo e alternativa
sem JavaScript. Os antigos `back_end/Servidor.py` e `front_end/js/script.js` foram
substituídos pela aplicação `backend.app` e pelos scripts em `frontend/js/`.

## Testes

Os comandos abaixo exigem os arquivos da pasta `tests`. Nesta cópia de trabalho,
esses arquivos estão excluídos localmente; restaure-os antes de executar a suíte.
Uma execução com zero testes não valida o projeto.

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
node --test tests/enquadramento.test.mjs
```

Os testes usam uma pasta temporária para imagens e simulam a conexão do diagnóstico, sem alterar o MySQL nem os uploads reais.
Os testes de enquadramento usam o executor nativo do Node.js, sem pacotes npm.

Veja o guia de edição do [frontend](frontend/README.md). O formulário de fotos fica em `/Telas/fotos.html`.
