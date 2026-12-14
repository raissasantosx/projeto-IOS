from werkzeug.security import generate_password_hash
from database import consultar_um, inserir, get_conexao


def popular_banco():
    # SELECT: só popula se ainda não houver usuários
    if consultar_um("SELECT id FROM usuarios LIMIT 1"):
        return

    conexao = get_conexao()
    try:
        # commit=False: tudo é gravado junto no final (ou nada, se algo falhar)
        sql_autor = "INSERT INTO autores (nome, pais, usuario_id) VALUES (%s, %s, %s)"
        sql_livro = "INSERT INTO livros (titulo, ano, autor_id, usuario_id) VALUES (%s, %s, %s, %s)"
        sql_leitor = "INSERT INTO leitores (nome, usuario_id) VALUES (%s, %s)"
        sql_emprestimo = "INSERT INTO tabela_associativa (livro_id, leitor_id) VALUES (%s, %s)"

        usuario_id = inserir("INSERT INTO usuarios (login, senha) VALUES (%s, %s)",
                             ("admin@admin", generate_password_hash('123')), commit=False)

        autor1 = inserir(sql_autor, ("Romerito", "Brasil", usuario_id), commit=False)
        autor2 = inserir(sql_autor, ("Hugo", "Estados Unidos", usuario_id), commit=False)
        autor3 = inserir(sql_autor, ("Ciro", "Espanha", usuario_id), commit=False)

        livro1 = inserir(sql_livro, ("Dart", 2026, autor3, usuario_id), commit=False)
        livro2 = inserir(sql_livro, ("Flutter", 2000, autor3, usuario_id), commit=False)
        livro3 = inserir(sql_livro, ("Flask", 1900, autor1, usuario_id), commit=False)
        livro4 = inserir(sql_livro, ("Python", 2076, autor1, usuario_id), commit=False)
        livro5 = inserir(sql_livro, ("MySQL", 1800, autor2, usuario_id), commit=False)
        livro6 = inserir(sql_livro, ("JavaScript", 2027, autor2, usuario_id), commit=False)

        leitor1 = inserir(sql_leitor, ("Ana", usuario_id), commit=False)
        leitor2 = inserir(sql_leitor, ("Bruno", usuario_id), commit=False)
        leitor3 = inserir(sql_leitor, ("Carla", usuario_id), commit=False)

        for livro_id, leitor_id in [(livro1, leitor1), (livro3, leitor1), (livro4, leitor1),
                                    (livro2, leitor2), (livro5, leitor2),
                                    (livro1, leitor3), (livro6, leitor3)]:
            inserir(sql_emprestimo, (livro_id, leitor_id), commit=False)

        conexao.commit()
    except Exception:
        conexao.rollback()
        raise


if __name__ == "__main__":
    # Uso: python seed.py  (cria o banco/tabelas, se preciso, e insere os dados de exemplo)
    from app import app

    with app.app_context():
        popular_banco()
    print("Banco populado com sucesso.")
