# Sistema de Gerenciamento de Biblioteca Web

## Tema Escolhido
Sistema para gestão de acervo bibliográfico, controle de autores e empréstimos/leituras efetuadas por leitores.

## Integrantes do Grupo
- **[BRENDA WALSH DE MEDEIROS PEREIRA]**: Responsável pelas rotas do módulo de Autores, rotas de cadastro de usuário e Readme do projeto.
- **[EMILLY MIRELY MARIZ DE ANDRADE]**: Responsável pelas rotas do módulo de Livros, criação do modelo Usuario em models.py, implementação das rotas de login e logout, e Readme do projeto.
- **[LUCAS GABRIEL DE ARAÚJO DIAS]**: Responsável pelos Blueprints e pelo HTML e CSS das páginas de Início, Cadastro, Login e Cadastro de livro, além da função de emprestar livro.
- **[RAÍSSA DOS SANTOS MEDEIROS]**: Responsável pela implementação dos módulos Autor, Livro e Leitor, juntamente com os relacionamentos, além da criação da engine e da função criar_banco.

## Descrição do Sistema
O Sistema possui módulos de Autor, Livro, Leitor e Autenticação. Permite o cadastro e gerenciamento completo de autores, a vinculação de livros aos seus respectivos autores, o controle de leitores cadastrados e o registro de empréstimos entre leitores e livros através de uma tabela associativa. Conta também com controle de acesso através de autenticação de usuários (login, cadastro e logout). 

## Entidades do Sistema
1. **Autor**: Representa o autor responsável pelas obras.
2. **Livro**: Representa a obra cadastrada na biblioteca.
3. **Leitor**: Representa os leitores que possuem vínculo de leitura com os livros.
4. **Usuario**: Representa os acessos ao sistema para autenticação.

## Relacionamentos
- **1:N (Um para Muitos)**: Um Autor pode possuir vários Livros cadastrados, enquanto cada Livro pertence a um único Autor.
- **N:N (Muitos para Muitos)**: Um Leitor pode pegar emprestado/ler vários Livros, e um Livro pode ser lido por vários Leitores.

## Banco de Dados (MySQL, sem ORM)
O sistema **não usa ORM**: a conexão é feita com o driver PyMySQL e todas as operações são comandos SQL escritos à mão, com parâmetros (`%s`) para evitar SQL Injection.

| Requisito | Onde está |
|---|---|
| Conexão com o banco | `database.py` (`conectar`, `get_conexao`, `fechar_conexao`) |
| Criação do banco e das tabelas | `schema_mysql.sql` e `database.criar_banco()` |
| INSERT | `database.inserir()`, usado em `controllers/*/routes.py` e `seed.py` |
| SELECT | `database.consultar()` e `database.consultar_um()`, usados em todos os controllers |
| UPDATE | `database.executar()`: `editar_autor`, `editar_livro`, `editar_leitor` |
| DELETE | `database.executar()`: `excluir_autor`, `remover_livro`, `excluir_leitor`, `devolver_livro` |

Cada comando SQL está comentado (`# INSERT`, `# SELECT`, `# UPDATE`, `# DELETE`) dentro das rotas. As tabelas são `usuarios`, `autores`, `livros`, `leitores` e a associativa `tabela_associativa` (relação N:N entre livros e leitores), em InnoDB com `utf8mb4`.

## Instalação na Máquina Virtual (Debian + Apache 2 + MySQL)
Pré-requisito: MySQL já instalado na VM conforme o material da disciplina (root com senha, `mysql_secure_installation` com VALIDATE PASSWORD em nível STRONG e login remoto do root desativado). O sistema roda dentro da VM, junto com o MySQL, e é acessado em **https://www.meusistema.local**.

**1. Conferir o MySQL**
```bash
sudo systemctl status mysql        # deve estar "active (running)"
mysql -u root -p                   # entra com a senha do root; QUIT; para sair
```

**2. Instalar os pacotes**
```bash
sudo apt update
sudo apt install -y apache2 libapache2-mod-wsgi-py3 python3-venv python3-pip openssl unzip
```

**3. Levar o projeto para a VM** (na máquina física, troque USUARIO e IP_DA_VM)
```bash
scp projeto-PSI-mysql-sem-orm.zip USUARIO@IP_DA_VM:~/
```
Na VM:
```bash
unzip projeto-PSI-mysql-sem-orm.zip
sudo cp -r projeto-PSI-main /opt/meusistema
cd /opt/meusistema
```

**4. Criar o banco e o usuário do sistema**
Edite a senha em `deploy/criar_usuario_mysql.sql` (precisa cumprir a política STRONG: 8+ caracteres com maiúsculas, minúsculas, números e símbolos) e execute:
```bash
sudo nano deploy/criar_usuario_mysql.sql
mysql -u root -p < deploy/criar_usuario_mysql.sql
mysql -u biblioteca -p -e "SHOW DATABASES;"      # confere o login do novo usuário
```

**5. Ambiente virtual e dependências**
```bash
sudo python3 -m venv env
sudo env/bin/pip install -r requirements.txt
```

**6. Configurar a conexão (.env)**
```bash
sudo cp .env.example .env
sudo nano .env       # DB_PASSWORD = a senha do passo 4 (entre aspas simples); SECRET_KEY = texto aleatório
```
Teste a conexão:
```bash
sudo env/bin/python -c "from database import conectar; print(conectar().get_server_info())"
```
Deve imprimir a versão do MySQL (ex.: `8.0.x`).

**7. Criar as tabelas e popular (opcional)**
```bash
sudo env/bin/python seed.py
```
Cria as tabelas e o usuário `admin@admin` (senha `123`) com dados de exemplo. Sem o seed, as tabelas são criadas mesmo assim quando o sistema inicia.

**8. Permissões** (o Apache roda como `www-data`)
```bash
sudo chown -R root:www-data /opt/meusistema
sudo chmod 640 /opt/meusistema/.env
```

**9. Certificado HTTPS (autoassinado)**
```bash
bash deploy/gerar_certificado.sh
```

**10. Configurar o Apache**
```bash
sudo cp deploy/apache-meusistema.conf /etc/apache2/sites-available/meusistema.conf
sudo a2enmod ssl wsgi
sudo a2dissite 000-default
sudo a2ensite meusistema
sudo apache2ctl configtest         # deve terminar com "Syntax OK"
sudo systemctl restart apache2
```
(O aviso AH00558 sobre "fully qualified domain name" pode ser ignorado. Se já existir outro site na aula usando `meusistema.local`, desative-o com `sudo a2dissite NOME` e veja a lista em `/etc/apache2/sites-enabled/`.)

**11. Apontar www.meusistema.local para a VM**
Na VM, descubra o IP com `hostname -I`. Na máquina onde está o navegador, edite o arquivo hosts como administrador:
- Windows: `C:\Windows\System32\drivers\etc\hosts`
- Linux/Mac: `/etc/hosts`

```
192.168.56.10   www.meusistema.local
```
(troque pelo IP da VM; a placa de rede da VM deve ser *Bridge* ou *Host-only*. Se for *NAT*, crie um redirecionamento de portas 443 → 443 e use `127.0.0.1   www.meusistema.local`.)

**12. Acessar**
Abra `https://www.meusistema.local`. O navegador avisa que o certificado é autoassinado: clique em *Avançado > Continuar*. Entre com `admin@admin` / `123` (se rodou o seed). Para conferir os dados direto no banco:
```bash
mysql -u biblioteca -p biblioteca -e "SELECT id, titulo, ano FROM livros;"
```

### Problemas comuns
| Sintoma | Causa e solução |
|---|---|
| "Internal Server Error" | Veja o motivo em `sudo tail -n 30 /var/log/apache2/meusistema_error.log` |
| `ERROR 1819 ... does not satisfy the current policy` | Senha do usuário fraca para a política STRONG: use uma mais forte |
| `Access denied for user 'biblioteca'@'localhost'` | Senha do `.env` diferente da criada no passo 4 |
| `Access denied for user 'root'@'localhost'` no log | O `.env` não foi lido: confira o nome (`.env`, sem `.txt`) e as permissões do passo 8 |
| `Can't connect to MySQL server` | `sudo systemctl start mysql` |
| `No module named 'pymysql'` | Dependências não instaladas no `env` (passo 5) |
| Alterou `.env` ou o código | `sudo systemctl restart apache2` |
| Navegador não acha o endereço | Arquivo hosts (passo 11) ou rede da VM |

> Alternativa: se o sistema rodar na máquina física e só o MySQL ficar na VM, use o IP da VM em `DB_HOST`, confira o `bind-address` do MySQL (precisa aceitar conexões de rede) e crie o usuário `'biblioteca'@'%'` (linhas comentadas em `deploy/criar_usuario_mysql.sql`); o root não acessa remotamente.

## Executar em desenvolvimento (sem Apache)
```bash
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # edite com os dados do MySQL
python seed.py              # opcional
python app.py               # http://127.0.0.1:5000
```

## Principais dificuldades encontradas
Na verificação do autor para impedir que ele fizesse o cadastro novamente; 
Na logica da tabela associativa; 
No erro de pegar o id do leitor e do livro;

## Declaração de autoria
Declaro que desenvolvi este projeto compreendendo o código entregue e que sou
capaz de explicar e modificar suas partes principais. 
\
Uso de IA: \
\
[ ] Não utilizei IA generativa. \
[X] Utilizei IA generativa e descrevo abaixo onde e como foi utilizada. \
\
Descrição do uso, se houver:\
Foi utilizado como auxilio para tirar dúvidas, como, por exemplo, na verificação do autor, para impedir que ele fizesse o cadastro novamente; na lógica da tabela associativa; no erro de pegar o id do leitor e do livro.
