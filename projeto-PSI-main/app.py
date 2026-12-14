import os

import pymysql
from flask import Flask, flash, redirect, render_template, request, url_for, session as flask_session
from werkzeug.middleware.proxy_fix import ProxyFix

from database import criar_banco, fechar_conexao
from controllers.auth import auth_bp
from controllers.livros import livros_bp
from controllers.autores import autores_bp
from controllers.leitores import leitores_bp

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'chave_secreta')

# Atrás do Nginx (HTTPS) o Flask passa a usar os cabeçalhos X-Forwarded-*,
# gerando links e redirecionamentos com https://www.meusistema.local
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

app.register_blueprint(auth_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(autores_bp)
app.register_blueprint(leitores_bp)

# Fecha a conexão com o MySQL ao final de cada requisição.
app.teardown_appcontext(fechar_conexao)

criar_banco()


@app.errorhandler(pymysql.err.IntegrityError)
@app.errorhandler(pymysql.err.DataError)
def erro_de_dados(erro):
    # O MySQL (modo estrito) rejeita textos maiores que a coluna, números fora
    # do intervalo, valores duplicados em colunas únicas e vínculos inexistentes
    # (chave estrangeira): avisa em vez de dar erro 500.
    flash('Não foi possível salvar: dado duplicado, muito longo ou inválido.')
    return redirect(request.referrer or url_for('index'))


@app.route('/')
def index():
    if 'usuario_login' not in flask_session:
        return render_template('index.html', usuario=None)
    usuario = flask_session['usuario_login']
    return render_template('index.html', usuario=usuario)

if __name__ == '__main__':
    app.run(debug=True)
