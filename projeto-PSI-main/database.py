"""Conexão com o MySQL e funções auxiliares para executar SQL (sem ORM).

Todas as consultas do sistema são comandos SQL escritos à mão (SELECT, INSERT,
UPDATE e DELETE) e executados com o driver PyMySQL, usando parâmetros (%s)
para evitar SQL Injection.
"""
import os
import re
from pathlib import Path

import pymysql
from dotenv import load_dotenv
from flask import g

# Lê o .env que fica na mesma pasta deste arquivo (e não na pasta de onde o programa
# foi iniciado), para funcionar também quando o Apache executa o sistema.
load_dotenv(Path(__file__).with_name(".env"))

# Dados da conexão. Em produção apontam para o MySQL instalado na máquina
# virtual (veja o arquivo .env / .env.example).
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "biblioteca")

ARQUIVO_SCHEMA = Path(__file__).with_name("schema_mysql.sql")


# ---------------------------------------------------------------- CONEXÃO
def conectar(com_banco=True):
    """Abre uma nova conexão com o servidor MySQL."""
    parametros = dict(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,  # cada linha vira um dicionário
        connect_timeout=10,
    )
    if com_banco:
        parametros["database"] = DB_NAME
    return pymysql.connect(**parametros)


def get_conexao():
    """Uma conexão por requisição: aberta no primeiro uso e fechada ao final."""
    if "conexao" not in g:
        g.conexao = conectar()
    return g.conexao


def fechar_conexao(exc=None):
    conexao = g.pop("conexao", None)
    if conexao is not None:
        conexao.close()  # transações não confirmadas são descartadas


# ------------------------------------------------------- COMANDOS SQL (CRUD)
def consultar(sql, params=None):
    """SELECT: devolve uma lista de dicionários (lista vazia se não houver linhas)."""
    with get_conexao().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()


def consultar_um(sql, params=None):
    """SELECT: devolve apenas a primeira linha (dicionário) ou None."""
    with get_conexao().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone()


def inserir(sql, params=None, commit=True):
    """INSERT: devolve o id gerado (AUTO_INCREMENT)."""
    conexao = get_conexao()
    try:
        with conexao.cursor() as cursor:
            cursor.execute(sql, params)
            novo_id = cursor.lastrowid
        if commit:
            conexao.commit()
        return novo_id
    except Exception:
        conexao.rollback()
        raise


def executar(sql, params=None, commit=True):
    """UPDATE / DELETE: devolve a quantidade de linhas afetadas."""
    conexao = get_conexao()
    try:
        with conexao.cursor() as cursor:
            cursor.execute(sql, params)
            afetadas = cursor.rowcount
        if commit:
            conexao.commit()
        return afetadas
    except Exception:
        conexao.rollback()
        raise


# ------------------------------------------------------- CRIAÇÃO DO BANCO
def _comandos_sql(texto):
    linhas = [l for l in texto.splitlines() if not l.strip().startswith("--")]
    return [c.strip() for c in "\n".join(linhas).split(";") if c.strip()]


def criar_banco():
    """Cria o database e as tabelas (CREATE TABLE) que ainda não existirem."""
    # 1) CREATE DATABASE
    try:
        conexao = conectar(com_banco=False)
        try:
            nome = DB_NAME.replace("`", "``")
            with conexao.cursor() as cursor:
                cursor.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{nome}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            conexao.commit()
        finally:
            conexao.close()
    except pymysql.err.MySQLError:
        # Sem permissão para criar bancos (ou servidor fora do ar): segue em frente.
        # Se o banco realmente não existir, o passo 2 mostra o erro verdadeiro.
        pass

    # 2) CREATE TABLE (comandos do schema_mysql.sql) apenas para tabelas ausentes
    comandos = [c for c in _comandos_sql(ARQUIVO_SCHEMA.read_text(encoding="utf-8"))
                if c.upper().startswith("CREATE TABLE")]
    conexao = conectar()
    try:
        with conexao.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            existentes = {str(list(linha.values())[0]).lower() for linha in cursor.fetchall()}
            for comando in comandos:
                tabela = re.search(r"CREATE TABLE(?: IF NOT EXISTS)?\s+`?(\w+)`?", comando, re.I).group(1)
                if tabela.lower() not in existentes:
                    cursor.execute(comando)
        conexao.commit()
    finally:
        conexao.close()
