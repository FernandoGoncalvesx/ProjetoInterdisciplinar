
import hashlib
import re
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin, urlparse
import logging
import mimetypes
from pathlib import Path

from backend.models.noticia import noticia_existe, salvar_se_nova, timer_busca, preparar_noticias, registrar_coleta

from playwright.sync_api import Error as PlaywrightError, sync_playwright


logger = logging.getLogger(__name__)
PASTA_IMAGENS = Path(__file__).resolve().parents[2] / "frontend" / "assets" / "noticias"

#Baixa a imagem extraída da notícia e a salva internamente
def _baixar_imagem(page, imagem_url):
    if not imagem_url:
        return None

    try:
        resposta = page.context.request.get(imagem_url)
    except PlaywrightError as erro:
        logger.warning("Falha ao baixar imagem %s: %s", imagem_url, erro)
        return None

    if not resposta.ok:
        logger.warning("Falha ao baixar imagem %s: HTTP %s", imagem_url, resposta.status)
        return None

    tipo_conteudo = resposta.headers.get("content-type", "").split(";", 1)[0].lower()
    if not tipo_conteudo.startswith("image/"):
        logger.warning(
            "Resposta da imagem %s não é uma imagem: %s",
            imagem_url,
            tipo_conteudo or "tipo desconhecido",
        )
        return None

    extensao = mimetypes.guess_extension(tipo_conteudo) or ".img"
    nome_arquivo = hashlib.sha256(imagem_url.encode("utf-8")).hexdigest()[:20] + extensao
    PASTA_IMAGENS.mkdir(parents=True, exist_ok=True)
    (PASTA_IMAGENS / nome_arquivo).write_bytes(resposta.body())

    return f"/assets/noticias/{nome_arquivo}"


def crawler_noticias ():
    preparar_noticias()
    #Verifica se a última busca não foi feita recentemente
    #Bloqueia requisições múltiplas e mantem o banco de dados atualizado a cada hora
    if(timer_busca() == False):
        return {"mensagem": "As notícias já estão atualizadas. Uma nova coleta será permitida após uma hora"}
    
    #Seta os valores padrões para a busca inicial de links das notícias
    url_noticias = 'https://www.cbf.com.br/selecao-brasileira/noticias/selecao-feminina-principal'
    pref_links = '/selecao-brasileira/noticias/'
    seletor_links = f'a[href^="{pref_links}"][href*="selecao-feminina-principal/"]'

    with sync_playwright() as playwright:
        #Lança o navegador em modo headless
        browser = playwright.chromium.launch(headless=True)
        try:
            #Recupera todos os links de notícias da página inicial
            page = browser.new_page()
            page.goto(url_noticias, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector(seletor_links, timeout=15000)
            links = page.locator(seletor_links).evaluate_all(
                "(elementos) => [...new Set(elementos.map(a => a.getAttribute('href')))]"
            )

            #Percorre cada link para extrair os dados da notícia, como título, autor, imagem e texto
            links = [link for link in links if 'selecao-feminina-principal/' in link]
            if not links:
                raise ValueError("Nenhuma matéria da seleção feminina encontrada na CBF.")
            for link in links:
                fonte_url = urljoin("https://www.cbf.com.br", link)
                if urlparse(fonte_url).hostname != "www.cbf.com.br":
                    continue
                page.goto(fonte_url, wait_until="domcontentloaded", timeout=30000)

                page.wait_for_selector('h1', timeout=15000)
                titulo = page.locator('h1').evaluate_all(
                            "(elementos) => [...new Set(elementos.map(a => a.textContent))]"
                        )[0].strip()
                data_meta = page.locator('meta[property="article:published_time"], time[datetime]').first
                data_texto = None
                if data_meta.count():
                    data_texto = data_meta.get_attribute('content') or data_meta.get_attribute('datetime')
                publicado_em = extrair_data_publicacao(data_texto, page.locator('body').inner_text())

                page.wait_for_selector('div[class*="body-content-article"] > p:not(:has(img))', timeout=15000)
                textos = page.locator('div[class*="body-content-article"] > p:not(:has(img))').evaluate_all(
                    "(elementos) => [...new Set(elementos.map(a => a.textContent))]"
                )
                texto_noticia = "\n\n".join(texto.strip() for texto in textos)

                imagem_locator = page.locator(
                    'div[class *="styles_cover"] > img'
                ).first
                imagem_url = None
                if imagem_locator.count():
                    imagem_original_url = imagem_locator.evaluate(
                        "(imagem) => imagem.currentSrc || imagem.src"
                    )
                    imagem_url = _baixar_imagem(page, imagem_original_url)

                page.wait_for_selector('div[class*="authorContainer"]', timeout=15000)
                autor = page.locator('div[class*="authorContainer"]').evaluate_all(
                    "(elementos) => [...new Set(elementos.map(a => a.textContent))]"
                )[0].strip()

                salvar_se_nova(titulo, autor, imagem_url, texto_noticia, publicado_em, fonte_url)
        finally:
            browser.close()
        registrar_coleta()
        return {"mensagem": "Crawler finalizado e notícias salvas no banco de dados."}


def extrair_data_publicacao(valor, texto):
    if valor:
        try:
            data = datetime.fromisoformat(valor.replace("Z", "+00:00"))
            if data.tzinfo:
                data = data.astimezone(timezone(timedelta(hours=-3))).replace(tzinfo=None)
            return data
        except ValueError:
            pass
    encontrado = re.search(r"\b(\d{2}/\d{2}/\d{4})\s*-\s*(\d{2}:\d{2})", texto)
    if encontrado:
        try:
            return datetime.strptime(" ".join(encontrado.groups()), "%d/%m/%Y %H:%M")
        except ValueError:
            pass
    return None


if __name__ == "__main__":
    print(crawler_noticias())
