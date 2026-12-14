from flask import request, redirect, url_for, render_template, flash, session as flask_session
from database import consultar, consultar_um, inserir, executar
from controllers.leitores import leitores_bp

@leitores_bp.route('/cadastrar_leitor', methods = ['POST', 'GET'])
def cadastrar_leitor():
    if request.method == 'POST':
       nome = request.form.get('nome')

       if not nome:
           flash('Preencha todos os campos!')
           return render_template('leitores/cadastrar_leitor.html')

       usuario_id = flask_session['usuario_id']

       # INSERT
       inserir("INSERT INTO leitores (nome, usuario_id) VALUES (%s, %s)", (nome, int(usuario_id)))

       flash('Leitor cadastrado.')
       return redirect(url_for('leitores.listar_leitores'))
    return render_template('leitores/cadastrar_leitor.html')

@leitores_bp.route('/leitores')
def listar_leitores():
    # SELECT: todos os leitores
    leitores = consultar("SELECT id, nome, usuario_id FROM leitores ORDER BY id")
    return render_template('leitores/listar_leitores.html', leitores=leitores)

@leitores_bp.route('/leitores_do_usuario')
def listar_leitores_do_usuario():
    usuario_id = flask_session['usuario_id']
    # SELECT: apenas os leitores cadastrados pelo usuário logado
    leitores = consultar("SELECT id, nome, usuario_id FROM leitores WHERE usuario_id = %s ORDER BY id",
                         (usuario_id,))
    return render_template('leitores/listar_leitores.html', leitores=leitores, usuario=usuario_id)

@leitores_bp.route('/livros_do_leitor/<int:leitor_id>')
def livros_emprestados(leitor_id):
    leitor = consultar_um("SELECT id, nome FROM leitores WHERE id = %s", (leitor_id,))
    if not leitor:
        flash("Leitor não encontrado")
        return redirect(url_for('leitores.listar_leitores'))

    # SELECT com JOIN: livros emprestados ao leitor (tabela associativa)
    livros = consultar(
        "SELECT l.id, l.titulo, l.ano, a.nome AS autor_nome "
        "FROM livros l "
        "JOIN tabela_associativa ta ON ta.livro_id = l.id "
        "JOIN autores a ON a.id = l.autor_id "
        "WHERE ta.leitor_id = %s ORDER BY l.id", (leitor_id,))

    return render_template('leitores/livros_emprestados.html', leitor=leitor, livros=livros)

@leitores_bp.route('/editar_leitor/<int:leitor_id>', methods = ['POST', 'GET'])
def editar_leitor(leitor_id):
    leitor = consultar_um("SELECT id, nome FROM leitores WHERE id = %s", (leitor_id,))
    if not leitor:
        return redirect(url_for('leitores.listar_leitores'))

    if request.method == 'POST':
        nome = request.form.get('nome')

        if nome:
            # UPDATE
            executar("UPDATE leitores SET nome = %s WHERE id = %s", (nome, leitor_id))
            return redirect(url_for('leitores.listar_leitores'))

        flash('Preencha os campos!')

    return render_template('leitores/editar_leitor.html', leitor=leitor)

@leitores_bp.route('/excluir_leitor/<int:leitor_id>')
def excluir_leitor(leitor_id):
    # DELETE: os empréstimos do leitor saem junto (ON DELETE CASCADE na tabela associativa)
    executar("DELETE FROM leitores WHERE id = %s", (leitor_id,))
    return redirect(url_for('leitores.listar_leitores'))
