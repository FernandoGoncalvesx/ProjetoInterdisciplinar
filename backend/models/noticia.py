from datetime import datetime, timedelta

from backend.models.banco import conectar_banco
from mysql.connector import Error

def listar_noticias(limite=None):
    with conectar_banco() as banco, banco.cursor(dictionary=True) as cursor:
        sufixo = " LIMIT 1" if limite == 1 else ""
        try:
            cursor.execute("SELECT id, titulo, autor, imagem_url, texto, publicado_em, fonte_url FROM noticias ORDER BY publicado_em DESC, id DESC" + sufixo)
        except Error as erro:
            if erro.errno != 1054:
                raise
            cursor.execute("SELECT id, titulo, autor, imagem_url, texto FROM noticias ORDER BY id DESC" + sufixo)
        return cursor.fetchall()


def noticia_existe(titulo):
    with conectar_banco() as banco, banco.cursor() as cursor:
        cursor.execute("SELECT id FROM noticias WHERE titulo = %s LIMIT 1", (titulo,))
        return cursor.fetchone() is not None


def preparar_noticias():
    with conectar_banco() as banco, banco.cursor() as cursor:
        cursor.execute("SHOW COLUMNS FROM noticias")
        colunas = {linha[0] for linha in cursor.fetchall()}
        for nome, tipo in {"publicado_em": "DATETIME NULL", "fonte_url": "VARCHAR(1000) NULL"}.items():
            if nome not in colunas:
                cursor.execute(f"ALTER TABLE noticias ADD COLUMN {nome} {tipo}")
        cursor.execute("CREATE TABLE IF NOT EXISTS coleta_noticias_estado (id INT PRIMARY KEY, atualizada_em DATETIME NOT NULL)")
        banco.commit()


def salvar_se_nova(titulo, autor, imagem_url, texto, publicado_em=None, fonte_url=None):
    with conectar_banco() as banco, banco.cursor() as cursor:
        cursor.execute("SELECT id FROM noticias WHERE titulo = %s LIMIT 1", (titulo,))
        existente = cursor.fetchone()
        if existente:
            cursor.execute("UPDATE noticias SET publicado_em=COALESCE(%s, publicado_em), fonte_url=COALESCE(%s, fonte_url), texto=%s WHERE id=%s",
                           (publicado_em, fonte_url, texto, existente[0]))
        else:
            cursor.execute("INSERT INTO noticias (titulo, autor, imagem_url, texto, publicado_em, fonte_url) VALUES (%s, %s, %s, %s, %s, %s)",
                           (titulo, autor, imagem_url, texto, publicado_em, fonte_url))
        banco.commit()
        return existente is None


def timer_busca():
    with conectar_banco() as banco, banco.cursor() as cursor:
        cursor.execute("SELECT atualizada_em FROM coleta_noticias_estado WHERE id=1")
        resultado = cursor.fetchone()
        return not resultado or resultado[0] <= datetime.now() - timedelta(hours=1)


def registrar_coleta():
    with conectar_banco() as banco, banco.cursor() as cursor:
        cursor.execute("REPLACE INTO coleta_noticias_estado (id, atualizada_em) VALUES (1, %s)", (datetime.now(),))
        banco.commit()
