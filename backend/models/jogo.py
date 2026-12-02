from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

FUSO = timezone(timedelta(hours=-3))


def listar_jogos():
    caminho = Path(__file__).resolve().parents[2] / "database" / "jogos_selecao_feminina.json"
    registros = json.loads(caminho.read_text(encoding="utf-8"))
    partidas = []
    for registro in registros:
        primeiro, segundo = registro["jogo"].split(" x ", 1)
        placar = registro["placar"]
        gols = [int(valor) for valor in placar.split(" x ")] if placar else [None, None]
        partidas.append(dict(
            data=datetime.strptime(registro["data"], "%Y-%m-%d"),
            sem_horario=True, mandante=primeiro, visitante=segundo,
            placar_mandante=gols[0], placar_visitante=gols[1],
            estadio=registro["local"], competicao=None, minuto=None,
            atualizado_em=None, situacao="FT" if placar else "TBD",
        ))
    return partidas


def agrupar_jogos(partidas):
    agora = datetime.now(FUSO).replace(tzinfo=None)
    hoje = agora.replace(hour=0, minute=0, second=0, microsecond=0)
    encerrados = {"FT", "AET", "PEN", "CANC", "ABD", "AWD", "WO"}
    ao_vivo = {"1H", "HT", "2H", "ET", "BT", "P", "LIVE", "INT", "SUSP"}
    grupos = {"proximos": [], "historico": []}
    for partida in partidas:
        situacao = partida.get("situacao")
        atual = (partida["data"] >= hoje if partida.get("sem_horario") else partida["data"] >= agora) or (situacao in ao_vivo and partida["data"] >= hoje)
        destino = "proximos" if atual and situacao not in encerrados else "historico"
        grupos[destino].append(partida)
    grupos["proximos"].sort(key=lambda jogo: jogo["data"])
    grupos["historico"].sort(key=lambda jogo: jogo["data"], reverse=True)
    return grupos
