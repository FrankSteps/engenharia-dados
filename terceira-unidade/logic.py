from conecta_dbs import ConectaPostgre as CP

conectaPost = CP()
conecta = conectaPost.connect_bd()


if conecta:
    conecta.close()

class SQL:
    """ Classe que contém todas as funcionalidades para a manipulação do banco de dados """
