from conecta_dbs import ConectaPostgre as CP
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()


class SQL:
    """Classe que contém todas as funcionalidades para a manipulação de banco de dados Postgre"""

    def __init__(self):
        self.conectaPost = CP()
        self.conecta = self.conectaPost.connect_bd()

    def fechar_conexao(self):
        if self.conecta and not self.conecta.closed:
            self.conecta.close()

    def add_to_bd(self, name, cpf, mat, id_turma, cod):
        name = str(name)
        cpf = str(cpf)
        mat = str(mat)
        id_turma = int(id_turma)
        cod = str(cod)

        try:
            with self.conecta.cursor() as cur:
                cur.execute(
                    "INSERT INTO universidade.usuario (cpf, nome) VALUES (%s, %s);",
                    (cpf, name)
                )
                cur.execute(
                    "INSERT INTO universidade.turma (id_turma, cod_disc) VALUES (%s, %s);",
                    (id_turma, cod)
                )
                cur.execute(
                    "INSERT INTO universidade.professor (mat_professor, cpf) VALUES (%s, %s);",
                    (mat, cpf)
                )
                cur.execute(
                    "INSERT INTO universidade.leciona (mat_professor, id_turma) VALUES (%s, %s);",
                    (mat, id_turma)
                )

            self.conecta.commit()

        except Exception as erro:
            self.conecta.rollback()
            raise erro

    def refresh_logic(self):
        try:
            with self.conecta.cursor() as cur:
                cur.execute("""
                    SELECT u.nome, u.cpf, p.mat_professor, t.id_turma, t.cod_disc
                    FROM universidade.usuario u
                    JOIN universidade.professor p USING(cpf)
                    JOIN universidade.leciona USING(mat_professor)
                    JOIN universidade.turma t USING(id_turma)
                    ORDER BY u.nome;
                """)
                return cur.fetchall()
        except Exception as erro:
            self.conecta.rollback()
            raise erro

    def update_data(self, cpf_antigo, mat_antiga, id_turma_antigo, name, cpf_novo, mat_nova, id_turma_novo, cod_novo):
        try:
            with self.conecta.cursor() as cur:
                cur.execute(
                    "UPDATE universidade.usuario SET cpf = %s, nome = %s WHERE cpf = %s;",
                    (str(cpf_novo), str(name), str(cpf_antigo))
                )
                cur.execute(
                    "UPDATE universidade.professor SET mat_professor = %s WHERE mat_professor = %s;",
                    (str(mat_nova), str(mat_antiga))
                )
                cur.execute(
                    "UPDATE universidade.turma SET id_turma = %s, cod_disc = %s WHERE id_turma = %s;",
                    (int(id_turma_novo), str(cod_novo), int(id_turma_antigo))
                )

            self.conecta.commit()

        except Exception as erro:
            self.conecta.rollback()
            raise erro

    def delete_data(self, mat_professor):
        mat_str = str(mat_professor)
        try:
            with self.conecta.cursor() as cur:
                cur.execute(
                    "SELECT cpf FROM universidade.professor WHERE mat_professor = %s;",
                    (mat_str,)
                )
                res_prof = cur.fetchone()

                cur.execute(
                    "SELECT id_turma FROM universidade.leciona WHERE mat_professor = %s;",
                    (mat_str,)
                )
                res_turma = cur.fetchone()

                cur.execute(
                    "DELETE FROM universidade.professor WHERE mat_professor = %s;",
                    (mat_str,)
                )

                if res_turma and res_turma[0] is not None:
                    cur.execute(
                        "DELETE FROM universidade.turma WHERE id_turma = %s;",
                        (res_turma[0],)
                    )

                if res_prof and res_prof[0] is not None:
                    cur.execute(
                        "DELETE FROM universidade.usuario WHERE cpf = %s;",
                        (res_prof[0],)
                    )

            self.conecta.commit()

        except Exception as erro:
            self.conecta.rollback()
            raise erro

    def consult(self, termo):
        padrao = f"%{termo.strip()}%"
        try:
            with self.conecta.cursor() as cur:
                cur.execute("""
                    SELECT u.nome, u.cpf, p.mat_professor, t.id_turma, t.cod_disc
                    FROM universidade.usuario u
                    JOIN universidade.professor p USING(cpf)
                    JOIN universidade.leciona USING(mat_professor)
                    JOIN universidade.turma t USING(id_turma)
                    WHERE u.nome ILIKE %s
                       OR CAST(u.cpf AS TEXT) ILIKE %s
                       OR p.mat_professor ILIKE %s
                       OR CAST(t.id_turma AS TEXT) ILIKE %s
                       OR t.cod_disc ILIKE %s
                    ORDER BY u.nome;
                """, (padrao, padrao, padrao, padrao, padrao))
                return cur.fetchall()
        except Exception as erro:
            self.conecta.rollback()
            raise erro

    def lista_info(self, function):
        """Retorna informações do banco a fim de verificar se os dados inseridos já existem"""
        queries = {
            1: "SELECT id_turma FROM universidade.turma;",
            2: "SELECT cpf FROM universidade.usuario;",
            3: "SELECT mat_professor FROM universidade.professor;"
        }

        query = queries.get(function)
        if not query:
            return []

        try:
            with self.conecta.cursor() as cur:
                cur.execute(query)
                resultados = [linha[0] for linha in cur.fetchall()]
                if function == 1:
                    return [int(item) for item in resultados]
                return [str(item) for item in resultados]
        except Exception as erro:
            self.conecta.rollback()
            raise erro


class NOSQL:
    """Classe com as funcionalidades de CRUD para o MongoDB (professores e alunos)"""

    # papel -> (campo embutido no usuário, lista na turma)
    PAPEIS = {"professor": "professores", "aluno": "alunos"}

    def __init__(self):
        uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.db = self.client[os.getenv("MONGO_DB", "universidade")]
        self.usuarios = self.db["usuarios"]
        self.turmas = self.db["turmas"]
        self.client.admin.command("ping")  # falha cedo se o Mongo não estiver acessível

    def fechar_conexao(self):
        self.client.close()

    def _lista(self, papel):
        if papel not in self.PAPEIS:
            raise ValueError("Papel inválido: use 'professor' ou 'aluno'.")
        return self.PAPEIS[papel]

    # ---------- CREATE ----------
    def add_to_bd(self, name, cpf, mat, id_turma, cod, papel="professor"):
        lista = self._lista(papel)
        cpf, mat, cod, id_turma = str(cpf), str(mat), str(cod), int(id_turma)

        self.usuarios.update_one(
            {"_id": cpf},
            {"$set": {"nome": str(name), f"{papel}.mat": mat}},
            upsert=True
        )
        self.turmas.update_one(
            {"_id": id_turma},
            {"$set": {"cod_disc": cod}, "$addToSet": {lista: mat}},
            upsert=True
        )

    # ---------- READ ----------
    def refresh_logic(self, papel="professor"):
        """Retorna tuplas (nome, cpf, mat, id_turma, cod_disc), igual à classe SQL"""
        lista = self._lista(papel)
        linhas = []
        for u in self.usuarios.find({papel: {"$exists": True}}):
            mat = u[papel]["mat"]
            for t in self.turmas.find({lista: mat}):
                linhas.append((u["nome"], u["_id"], mat, t["_id"], t["cod_disc"]))
        return sorted(linhas, key=lambda l: l[0])

    def consult(self, termo, papel="professor"):
        termo = termo.strip().lower()
        return [l for l in self.refresh_logic(papel)
                if any(termo in str(campo).lower() for campo in l)]

    # ---------- UPDATE ----------
    def update_data(self, cpf_antigo, mat_antiga, id_turma_antigo, name,
                    cpf_novo, mat_nova, id_turma_novo, cod_novo, papel="professor"):
        lista = self._lista(papel)
        cpf_antigo, cpf_novo = str(cpf_antigo), str(cpf_novo)
        mat_antiga, mat_nova = str(mat_antiga), str(mat_nova)
        id_turma_antigo, id_turma_novo = int(id_turma_antigo), int(id_turma_novo)

        doc = self.usuarios.find_one({"_id": cpf_antigo})
        if not doc:
            raise ValueError("Usuário não encontrado.")
        doc["nome"] = str(name)
        doc[papel] = {"mat": mat_nova}

        if cpf_novo != cpf_antigo:          # _id é imutável: insere o novo e apaga o antigo
            doc["_id"] = cpf_novo
            self.usuarios.insert_one(doc)
            self.usuarios.delete_one({"_id": cpf_antigo})
        else:
            self.usuarios.replace_one({"_id": cpf_antigo}, doc)

        # sai da turma antiga e entra na nova
        self.turmas.update_one({"_id": id_turma_antigo}, {"$pull": {lista: mat_antiga}})
        self.turmas.update_one(
            {"_id": id_turma_novo},
            {"$set": {"cod_disc": str(cod_novo)}, "$addToSet": {lista: mat_nova}},
            upsert=True
        )
        self._limpar_turma_vazia(id_turma_antigo)

    # ---------- DELETE ----------
    def delete_data(self, mat, papel="professor"):
        lista = self._lista(papel)
        mat = str(mat)

        usuario = self.usuarios.find_one({f"{papel}.mat": mat})
        turmas = [t["_id"] for t in self.turmas.find({lista: mat})]

        self.turmas.update_many({lista: mat}, {"$pull": {lista: mat}})
        for id_t in turmas:
            self._limpar_turma_vazia(id_t)

        if usuario:
            outros = [p for p in self.PAPEIS if p != papel and p in usuario]
            if outros:                       # ainda tem outro papel: só remove este
                self.usuarios.update_one({"_id": usuario["_id"]}, {"$unset": {papel: ""}})
            else:
                self.usuarios.delete_one({"_id": usuario["_id"]})

    def _limpar_turma_vazia(self, id_turma):
        self.turmas.delete_one({"_id": id_turma, "professores": {"$size": 0}, "alunos": {"$size": 0}})

    # ---------- Validações (mesma ideia do lista_info da SQL) ----------
    def lista_info(self, function, papel="professor"):
        if function == 1:
            return [t["_id"] for t in self.turmas.find({}, {"_id": 1})]
        if function == 2:
            return [u["_id"] for u in self.usuarios.find({}, {"_id": 1})]
        if function == 3:
            return [u[papel]["mat"] for u in self.usuarios.find({papel: {"$exists": True}})]
        return []