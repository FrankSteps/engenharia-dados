import json
import psycopg2
from pymongo import MongoClient

MONGO_URI = "mongodb+srv://<user_name>:<password>@clustern.xxxx.mongodb.net/"
PG_DSN = "host=localhost port=5432 dbname=universidade user=postgres password=postgres"

COLECOES = [
    "departamento", "semestre", "disciplina",
    "professor", "turma", "estudante",
    "curso", "plano", "alocacao"
]

mongo_db = MongoClient(MONGO_URI)["Universidade"]
pg_conn = psycopg2.connect(PG_DSN)
cur = pg_conn.cursor()

cur.execute("CREATE SCHEMA IF NOT EXISTS stg_mongo;")

for col in COLECOES:
    cur.execute(f"DROP TABLE IF EXISTS stg_mongo.{col};")
    cur.execute(f"CREATE TABLE stg_mongo.{col} (doc jsonb);")
    docs = list(mongo_db[col].find({}))
    for d in docs:
        cur.execute(
            f"INSERT INTO stg_mongo.{col} (doc) VALUES (%s::jsonb);",
            (json.dumps(d, default=str),)
        )
    print(f"stg_mongo.{col}: {len(docs)} documentos carregados")

cur.execute("GRANT USAGE ON SCHEMA stg_mongo TO hop_etl;")
cur.execute("GRANT SELECT ON ALL TABLES IN SCHEMA stg_mongo TO hop_etl;")
pg_conn.commit()
cur.close()
pg_conn.close()
print("Concluido com sucesso!")
