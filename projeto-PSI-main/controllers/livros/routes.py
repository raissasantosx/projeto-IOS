from flask import request, redirect, url_for, render_template, flash, session as flask_session
from controllers.livros import livros_bp
from database import consultar, consultar_um, inserir, executar

# SELECT base da listagem de livros (JOIN com autores para mostrar o nome do autor)
SQL_LIVROS = ("SELECT l.id, l.titulo, l.ano, l.autor_id, a.nome AS autor_nome "
              "FROM livros l JOIN autores a ON a.id = l.autor_id ")

@livros_bp.route('/listar_livros')
def listar_livros():
    flask_session['usuario_id']  # exige usuário logado
    # SELECT: todos os livros
    livros = consultar(SQL_LIVROS + "ORDER BY l.id")
    return render_template('livros/listar_livros.html', livros=livros)

@livros_bp.route('/livros_do_usuario')
def listar_livros_do_usuario():
    usuario_id = flask_session['usuario_id']
    # SELECT: apenas os livros cadastrados pelo usuário logado
    livros = consultar(SQL_LIVROS + "WHERE l.usuario_id = %s ORDER BY l.id", (usuario_id,))
    return render_template('livros/listar_livros.html', livros=livros, usuario=usuario_id)

@livros_bp.route('/cadastrar_livro', methods=['POST', 'GET'])
def cadastrar_livro():
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        ano = request.form.get('ano')
        autor_id = request.form.get('autor_id')

        if not titulo or not ano or not autor_id:
            flash('Preencha todos os campos!')
            autores = consultar("SELECT id, nome FROM autores ORDER BY id")
            return render_template('livros/cadastro_livro.html', autores=autores)

        # SELECT: impede o mesmo livro (título + autor) duas vezes
        livro_cadastrado = consultar_um("SELECT id FROM livros WHERE titulo = %s AND autor_id = %s",
                                        (titulo, int(autor_id)))
        if livro_cadastrado:
            flash('Este livro já está cadastrado!')
            autores = consultar("SELECT id, nome FROM autores ORDER BY id")
            return render_template('livros/cadastro_livro.html', autores=autores)

        usuario_id = flask_session['usuario_id']

        # INSERT
        inserir("INSERT INTO livros (titulo, ano, autor_id, usuario_id) VALUES (%s, %s, %s, %s)",
                (titulo, int(ano), int(autor_id), int(usuario_id)))
        return redirect(url_for('livros.listar_livros'))

    autores = consultar("SELECT id, nome FROM autores ORDER BY id")
    return render_template('livros/cadastro_livro.html', autores=autores)

@livros_bp.route('/emprestar_livro', methods=['POST', 'GET'])
def emprestar_livro():
    if request.method == 'POST':
        livro_id = request.form.get('livro_id')
        leitor_id = request.form.get('leitor_id')

        if leitor_id and livro_id:
            # SELECT: o leitor já pegou esse livro?
            emprestimo = consultar_um(
                "SELECT livro_id FROM tabela_associativa WHERE livro_id = %s AND leitor_id = %s",
                (int(livro_id), int(leitor_id)))
            if not emprestimo:
                # INSERT na tabela associativa (relação N:N)
                inserir("INSERT INTO tabela_associativa (livro_id, leitor_id) VALUES (%s, %s)",
                        (int(livro_id), int(leitor_id)))
                return redirect(url_for('leitores.livros_emprestados', leitor_id=int(leitor_id)))

            flash('O leitor já emprestou esse livro')
            return redirect(url_for('livros.emprestar_livro'))

    leitores = consultar("SELECT id, nome FROM leitores ORDER BY id")
    livros = consultar("SELECT id, titulo FROM livros ORDER BY id")
    return render_template('livros/emprestar_livro.html', leitores=leitores, livros=livros)

@livros_bp.route('/devolver_livro/<int:id_livro>/<int:id_leitor>')
def devolver_livro(id_livro, id_leitor):
    livro = consultar_um("SELECT id FROM livros WHERE id = %s", (id_livro,))
    leitor = consultar_um("SELECT id FROM leitores WHERE id = %s", (id_leitor,))

    if not livro or not leitor:
        flash('Livro ou leitor não encontrado.')
        return redirect(url_for('livros.listar_livros'))

    # DELETE: remove o empréstimo da tabela associativa
    removidos = executar("DELETE FROM tabela_associativa WHERE livro_id = %s AND leitor_id = %s",
                         (id_livro, id_leitor))
    if removidos:
        flash('Livro devolvido com sucesso!')
    else:
        flash('O leitor não possui esse livro emprestado.')

    return redirect(url_for('leitores.livros_emprestados', leitor_id=id_leitor))


@livros_bp.route('/editar_livro/<int:id_livro>', methods=['POST', 'GET'])
def editar_livro(id_livro):
    livro = consultar_um("SELECT id, titulo, ano, autor_id FROM livros WHERE id = %s", (id_livro,))

    if not livro:
        flash("Livro não encontrado.")
        return redirect(url_for('livros.listar_livros'))

    if request.method == 'POST':
        # UPDATE
        executar("UPDATE livros SET titulo = %s, ano = %s, autor_id = %s WHERE id = %s",
                 (request.form.get('titulo'), int(request.form.get('ano')),
                  int(request.form.get('autor_id')), id_livro))
        return redirect(url_for('livros.listar_livros'))

    autores = consultar("SELECT id, nome FROM autores ORDER BY id")
    return render_template('livros/editar_livro.html', livro=livro, autores=autores)

# GET também é aceito porque o botão "Remover livro" da listagem é um link.
@livros_bp.route('/remover_livro/<int:id_livro>', methods=['GET', 'POST'])
def remover_livro(id_livro):
    # DELETE: os empréstimos do livro saem junto (ON DELETE CASCADE na tabela associativa)
    executar("DELETE FROM livros WHERE id = %s", (id_livro,))
    return redirect(url_for('livros.listar_livros'))

@livros_bp.route('/leitores_do_livro/<int:livro_id>')
def leitores_do_livro(livro_id):
    livro = consultar_um("SELECT id, titulo FROM livros WHERE id = %s", (livro_id,))
    if not livro:
        flash("Livro não encontrado")
        return redirect(url_for('livros.listar_livros'))

    # SELECT com JOIN: leitores que pegaram o livro
    leitores = consultar(
        "SELECT le.id, le.nome FROM leitores le "
        "JOIN tabela_associativa ta ON ta.leitor_id = le.id "
        "WHERE ta.livro_id = %s ORDER BY le.id", (livro_id,))

    return render_template('livros/leitores_do_livro.html', leitores=leitores, livro=livro)
