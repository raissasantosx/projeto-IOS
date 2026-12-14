-- Execute no MySQL da VM (entra com a senha do root definida na instalação):
--     mysql -u root -p < deploy/criar_usuario_mysql.sql
-- Cria o banco e um usuário exclusivo para o sistema.
--
-- ATENÇÃO: a instalação segura do MySQL foi feita com VALIDATE PASSWORD em nível STRONG,
-- então a senha precisa ter 8+ caracteres, maiúsculas, minúsculas, números e símbolos
-- (senão o MySQL responde "ERROR 1819: Your password does not satisfy the current policy").
-- Troque a senha abaixo e use a MESMA senha em DB_PASSWORD no arquivo .env.

CREATE DATABASE IF NOT EXISTS biblioteca CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'biblioteca'@'localhost' IDENTIFIED BY 'Troque@EstaSenha1';
GRANT ALL PRIVILEGES ON biblioteca.* TO 'biblioteca'@'localhost';

-- Só necessário se o sistema rodar FORA da VM (ex.: na sua máquina), acessando o MySQL da VM
-- (o root não acessa remotamente, por isso o usuário dedicado):
-- CREATE USER IF NOT EXISTS 'biblioteca'@'%' IDENTIFIED BY 'Troque@EstaSenha1';
-- GRANT ALL PRIVILEGES ON biblioteca.* TO 'biblioteca'@'%';

FLUSH PRIVILEGES;
