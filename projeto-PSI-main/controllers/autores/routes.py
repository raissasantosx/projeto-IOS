from flask import request, redirect, url_for, render_template, flash, session as flask_session
from database import consultar, consultar_um, inserir, executar
from controllers.autores import autores_bp

@autores_bp.route('/cadastrar_autores', methods = ['POST', 'GET'])
def cadastrar_autores():
    if request.method == 'POST':
       nome = request.form.get('nome')
       pais = request.form.get('pais')

       if not nome or not pais:
           flash('Preencha todos os campos!')
           return render_template('autores/cadastrar_autores.html')

       # SELECT: impede cadastrar o mesmo autor duas vezes
       autor_cadastrado = consultar_um("SELECT id FROM autores WHERE nome = %s", (nome,))
       if autor_cadastrado:
           flash('Esse autor já está cadastrado.')
           return render_template('autores/cadastrar_autores.html')

       usuario_id = flask_session['usuario_id']

       # INSERT
       inserir("INSERT INTO autores (nome, pais, usuario_id) VALUES (%s, %s, %s)",
               (nome, pais, int(usuario_id)))

       flash('Autor cadastrado.')
       return redirect(url_for('autores.listar_autores'))
    return render_template('autores/cadastrar_autores.html')

@autores_bp.route('/autores')
def listar_autores():
    # SELECT: todos os autores
    autores = consultar("SELECT id, nome, pais, usuario_id FROM autores ORDER BY id")
    return render_template('autores/listar_autores.html', autores=autores)

@autores_bp.route('/autores_do_usuario')
def listar_autores_do_usuario():
    usuario_id = flask_session['usuario_id']
    # SELECT: apenas os autores cadastrados pelo usuário logado
    autores = consultar("SELECT id, nome, pais, usuario_id FROM autores WHERE usuario_id = %s ORDER BY id",
                        (usuario_id,))
    return render_template('autores/listar_autores.html', autores=autores, usuario=usuario_id)

@autores_bp.route('/livros_do_autor/<int:autor_id>')
def livros_do_autor(autor_id):
    autor = consultar_um("SELECT id, nome, pais FROM autores WHERE id = %s", (autor_id,))
    if not autor:
        flash("Autor não encontrado")
        return redirect(url_for('autores.listar_autores'))

    # SELECT com JOIN: livros do autor
    livros = consultar(
        "SELECT l.id, l.titulo, l.ano, a.nome AS autor_nome "
        "FROM livros l JOIN autores a ON a.id = l.autor_id "
        "WHERE l.autor_id = %s ORDER BY l.id", (autor_id,))

    return render_template('autores/livros_do_autor.html', autor=autor, livros=livros)

@autores_bp.route('/editar_autor/<int:autor_id>', methods = ['POST', 'GET'])
def editar_autor(autor_id):
    autor = consultar_um("SELECT id, nome, pais FROM autores WHERE id = %s", (autor_id,))
    if not autor:
        return redirect(url_for('autores.listar_autores'))

    if request.method == 'POST':
        nome = request.form.get('nome')
        pais = request.form.get('pais')

        if nome and pais:
            outro_autor = consultar_um("SELECT id FROM autores WHERE nome = %s AND id <> %s",
                                       (nome, autor_id))
            if outro_autor:
                flash('Já existe outro autor com esse nome.')
                return render_template('autores/editar_autor.html', autor=autor)

            # UPDATE
            executar("UPDATE autores SET nome = %s, pais = %s WHERE id = %s", (nome, pais, autor_id))
            return redirect(url_for('autores.listar_autores'))

        flash('Preencha os campos!')

    return render_template('autores/editar_autor.html', autor=autor)

@autores_bp.route('/excluir_autor/<int:autor_id>')
def excluir_autor(autor_id):
    autor = consultar_um("SELECT id FROM autores WHERE id = %s", (autor_id,))
    if autor:
        # A chave estrangeira livros.autor_id impede apagar um autor que tem livros.
        livros = consultar_um("SELECT COUNT(*) AS total FROM livros WHERE autor_id = %s", (autor_id,))
        if livros['total'] > 0:
            flash('Não é possível remover um autor que possui livros cadastrados.')
            return redirect(url_for('autores.listar_autores'))

        # DELETE
        executar("DELETE FROM autores WHERE id = %s", (autor_id,))
    return redirect(url_for('autores.listar_autores'))
