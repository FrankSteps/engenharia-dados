from conecta_dbs import ConectaPostgre as CP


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