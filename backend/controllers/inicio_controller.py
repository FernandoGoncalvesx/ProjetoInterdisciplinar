from flask import Blueprint, render_template, current_app
from backend.controllers.jogos_controller import contexto_jogos

from backend.models.noticia import listar_noticias
from mysql.connector import Error


def noticia_destaque():
    try:
        noticias = listar_noticias(limite=1)
        return noticias[0] if noticias else None
    except (Error, ValueError):
        current_app.logger.warning("Destaque de notícias indisponível.")
        return None


inicio = Blueprint("inicio", __name__)


@inicio.get("/")
@inicio.get("/index.html")
def pagina():
    return render_template("paginas/inicio.html", pagina="index.html", destaque=noticia_destaque(), **contexto_jogos())


@inicio.get("/api/noticias/destaque")
def destaque():
    resposta = current_app.make_response(render_template("componentes/noticia_destaque.html", destaque=noticia_destaque()))
    resposta.headers["Cache-Control"] = "no-store"
    return resposta
