-- Para que users normais consigam criar e editar o banco de teste
GRANT ALL PRIVILEGES ON `test_%`.* TO 'cinema_user'@'%';
FLUSH PRIVILEGES;
