from psycopg2 import *
from dotenv import load_dotenv
import os
from pymongo import MongoClient
from pymongo.errors import PyMongoError

load_dotenv()

class ConectaPostgre:

    """ Classe com funções de conexão com o Postgre database """

    def __init__(self):
        self.conecta = None

    def connect_bd(self):
        try:
            pwd = os.getenv("DB_PASSWORD")
            host = os.getenv("HOST")
            db = os.getenv("DATABASE")
            port = os.getenv("PORT")
            user = os.getenv("DB_USER")

            self.conecta = connect(
                host=host,
                password=pwd,
                database=db,
                port=port,
                user=user,
                sslmode="require"
            )
        
        except Error as e:
            print(f"Erro ao reconhecer o banco de dados {e}")
            return None
        else:
            print("Database conectado com sucesso!")
            return self.conecta

    def encerra_connect(self):
        if self.conecta:
            self.conecta.close()

class ConectaMongo:
    """ Classe com funções para realizar e gerenciar conexão com o database MongoDB """

    def __init__(self):
        self.conecta = None
        self.database = None

    def connect_bd(self):
        try:
            uri = os.getenv("MONGO_URI")
            db = os.getenv("MONGO_DATABASE")

            self.conecta = MongoClient(uri, serverSelectionTimeoutMS=5000)

            # Verifica se a conexão realmente funciona
            self.conecta.admin.command("ping")

            self.database = self.conecta[db]

        except PyMongoError as e:
            print(f"Erro ao conectar ao MongoDB: {e}")
            return None

        else:
            print("MongoDB conectado com sucesso!")
            return self.database

    def encerra_connect(self):
        if self.conecta:
            self.conecta.close()
