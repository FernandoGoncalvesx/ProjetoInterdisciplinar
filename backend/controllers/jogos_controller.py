from flask import Blueprint, current_app, render_template
from backend.models.jogo import agrupar_jogos, listar_jogos

jogos = Blueprint("jogos", __name__)


def contexto_jogos():
    try:
        return agrupar_jogos(listar_jogos())
    except (OSError, ValueError, KeyError, TypeError):
        current_app.logger.warning("Consulta de jogos indisponível. Confira o arquivo JSON da agenda.")
        return dict(proximos=[], historico=[], banco_indisponivel=True)


@jogos.get("/Telas/proximos_jogos.html")
def pagina():
    return render_template("paginas/proximos_jogos.html", pagina="Telas/proximos_jogos.html", **contexto_jogos())
