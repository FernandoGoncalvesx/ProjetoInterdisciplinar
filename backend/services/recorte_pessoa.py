import logging
import os
from io import BytesIO
from pathlib import Path
from threading import Lock
from time import perf_counter
from types import SimpleNamespace

from backend.models.foto import FotoInvalida, RecorteIndisponivel

logger = logging.getLogger(__name__)

_trava = Lock()
_sessao = None


def recortar_pessoa(imagem):
    global _sessao

    if not _trava.acquire(blocking=False):
        raise RecorteIndisponivel(
            "Outra foto está sendo processada. Tente novamente em instantes."
        )

    try:
        try:
            inicio_preparo = perf_counter()
            sessao_nova = _sessao is None
            cache = Path(__file__).resolve().parents[1] / "cache_modelos"
            os.environ.setdefault("REMBG_HOME", str(cache))

            import onnxruntime as ort
            from rembg import new_session, remove

            if _sessao is None:
                usar_gpu = os.getenv("REMBG_DEVICE", "auto").strip().lower() != "cpu"
                # Prepara as bibliotecas CUDA quando disponíveis.
                if usar_gpu and "CUDAExecutionProvider" in ort.get_available_providers():
                    try:
                        ort.preload_dlls()
                    except Exception:
                        logger.warning(
                            "Não foi possível preparar as bibliotecas da GPU.",
                            exc_info=True,
                        )

                providers = ["CPUExecutionProvider"]

                if usar_gpu and "CUDAExecutionProvider" in ort.get_available_providers():
                    providers.insert(0, "CUDAExecutionProvider")

                try:
                    sessao = new_session(
                        "birefnet-portrait",
                        providers=providers,
                    )
                except Exception:
                    if "CUDAExecutionProvider" not in providers:
                        raise

                    logger.warning(
                        "Falha ao iniciar com GPU. Tentando CPU.",
                        exc_info=True,
                    )
                    sessao = new_session(
                        "birefnet-portrait",
                        providers=["CPUExecutionProvider"],
                    )

                ativos = sessao.inner_session.get_providers()
                logger.warning("Providers do BiRefNet: %s", ativos)
                _sessao = sessao

            print(f'[BiRefNet] Preparação: {perf_counter() - inicio_preparo:.2f} s '
                  f'({"sessão nova" if sessao_nova else "sessão reutilizada"})', flush=True)
            print(f'[BiRefNet] Providers: {_sessao.inner_session.get_providers()}', flush=True)
            print(f'[BiRefNet] Imagem: {imagem.width} x {imagem.height}', flush=True)
            tempo_ia = 0.0

            def prever(*args, **kwargs):
                nonlocal tempo_ia
                inicio = perf_counter()
                try:
                    return _sessao.predict(*args, **kwargs)
                finally:
                    tempo_ia += perf_counter() - inicio
                    print(f'[BiRefNet] IA (preparação da entrada, inferência e máscara): {tempo_ia:.2f} s', flush=True)

            # Mede predict sem alterar a sessão compartilhada nem o pipeline do rembg.
            inicio_remocao = perf_counter()
            resultado = remove(
                imagem,
                session=SimpleNamespace(predict=prever),
                decontaminate=True,
            ).convert("RGBA")
            tempo_bordas = perf_counter() - inicio_remocao - tempo_ia
            print(f'[BiRefNet] Bordas e composição RGBA: {tempo_bordas:.2f} s', flush=True)

        except Exception as erro:
            raise RecorteIndisponivel(
                "O recorte está indisponível. Verifique as dependências "
                "e o modelo no servidor."
            ) from erro

        inicio_enquadramento = perf_counter()
        alfa = resultado.getchannel("A")
        limites = alfa.point(
            lambda valor: 255 if valor > 30 else 0
        ).getbbox()

        if limites is None:
            raise FotoInvalida(
                "Não foi possível obter um recorte. "
                "Tente outra foto com a pessoa bem visível."
            )

        # A margem conserva fios semitransparentes próximos ao contorno.
        esquerda, topo, direita, base = limites
        margem = max(2, round(max(resultado.size) * 0.01))

        resultado = resultado.crop((
            max(0, esquerda - margem),
            max(0, topo - margem),
            min(resultado.width, direita + margem),
            min(resultado.height, base + margem),
        ))

        print(f'[BiRefNet] Ajuste de margens: {perf_counter() - inicio_enquadramento:.2f} s', flush=True)
        inicio_png = perf_counter()
        saida = BytesIO()
        resultado.save(saida, format="PNG")
        png = saida.getvalue()
        print(f'[BiRefNet] Geração do PNG: {perf_counter() - inicio_png:.2f} s', flush=True)
        return png

    finally:
        _trava.release()