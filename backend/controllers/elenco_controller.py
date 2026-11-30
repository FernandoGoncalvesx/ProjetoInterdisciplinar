import json
from pathlib import Path
from flask import Blueprint, abort, render_template

elenco = Blueprint("elenco", __name__)
ARQUIVO_ELENCO = Path(__file__).resolve().parents[1] / "dados" / "elenco_japao.json"


def listar_jogadoras():
    atletas = json.loads(ARQUIVO_ELENCO.read_text(encoding="utf-8"))
    return [
        {
            **atleta,
            "id": indice,
            "numero_camisa": atleta.get("numero_camisa"),
            "idade": atleta.get("idade"),
            "imagem_url": atleta.get("imagem_url"),
            "historia": atleta.get("historia"),
        }
        for indice, atleta in enumerate(atletas, start=1)
    ]


@elenco.get("/Telas/elenco.html")
def pagina():
    return render_template(
        "paginas/elenco.html",
        pagina="Telas/elenco.html",
        jogadoras=listar_jogadoras(),
    )


@elenco.get("/Telas/elenco/<int:jogadora_id>.html")
def detalhe(jogadora_id):
    atleta = next((item for item in listar_jogadoras() if item["id"] == jogadora_id), None)
    if atleta is None:
        abort(404)
    return render_template(
        "paginas/detalhe_atleta.html",
        pagina="Telas/elenco.html",
        atleta=atleta,
    )
