from datetime import datetime
from bson import ObjectId
from src.conecta_dbs import ConectaPostgre as CP, ConectaMongo as CM

class SQL:
    """Classe que contém todas as funcionalidades para a manipulação de banco de dados Postgre"""

    def __init__(self):
        self.conectaPost = CP()
        self.conecta = self.conectaPost.connect_bd()
        if self.conecta is None:
            raise ConnectionError("Não foi possível conectar ao PostgreSQL. Verifique o .env e o servidor.")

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
                if cur.rowcount == 0:
                    raise ValueError("Este professor foi alterado ou removido por outro usuário. Atualize a lista.")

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
                if not res_prof:
                    raise ValueError("Este professor já foi removido por outro usuário.")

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

                if res_prof[0] is not None:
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


class NoSQL:
    """Classe que contém todas as funcionalidades para manipulação do banco Universidade no MongoDB"""

    def __init__(self):
        self.conectaMongo = CM()
        self.db = self.conectaMongo.connect_bd()
        if self.db is None:
            raise ConnectionError("Não foi possível conectar ao MongoDB. Verifique o .env e o servidor.")
        self._garantir_schema_periodo()

    def fechar_conexao(self):
        self.conectaMongo.encerra_connect()

    def _garantir_schema_periodo(self):
        """Adiciona periodo_atual (1..15) em estudante.vinculo no $jsonSchema do MongoDB"""
        try:
            info = self.db.command("listCollections", filter={"name": "estudante"})
            batches = info.get("cursor", {}).get("firstBatch", [])
            if not batches:
                return
            validator = batches[0].get("options", {}).get("validator", {})
            schema = validator.get("$jsonSchema")
            if not schema:
                return
            vinculo_props = schema.get("properties", {}).get("vinculo", {}).get("properties")
            if isinstance(vinculo_props, dict) and "periodo_atual" not in vinculo_props:
                vinculo_props["periodo_atual"] = {
                    "bsonType": "int",
                    "minimum": 1,
                    "maximum": 15
                }
                self.db.command("collMod", "estudante", validator=validator)
        except Exception:
            pass

    def _proximo_id_turma(self):
        ultimo = self.db.turma.find_one(sort=[("id_turma", -1)])
        return int(ultimo["id_turma"]) + 1 if (ultimo and ultimo.get("id_turma") is not None) else 1

    def _proximo_id_vinculo(self):
        ultimo = self.db.estudante.find_one(
            {"vinculo.idVinculo": {"$type": "int"}},
            sort=[("vinculo.idVinculo", -1)]
        )
        if ultimo and ultimo.get("vinculo") and ultimo["vinculo"].get("idVinculo") is not None:
            return int(ultimo["vinculo"]["idVinculo"]) + 1
        return 1

    def _resolver_id_sala(self, sala_desc):
        existente = self.db.alocacao.find_one({"sala.descricao": sala_desc})
        if existente and existente.get("sala") and existente["sala"].get("id_sala") is not None:
            return int(existente["sala"]["id_sala"])
        ultimo = self.db.alocacao.find_one(sort=[("sala.id_sala", -1)])
        return int(ultimo["sala"]["id_sala"]) + 1 if (ultimo and ultimo.get("sala")) else 1

    def _resolver_id_horario(self, horario_desc):
        existente = self.db.alocacao.find_one({"horario.dia": horario_desc})
        if existente and existente.get("horario") and existente["horario"].get("id_horario") is not None:
            return int(existente["horario"]["id_horario"])
        ultimo = self.db.alocacao.find_one(sort=[("horario.id_horario", -1)])
        return int(ultimo["horario"]["id_horario"]) + 1 if (ultimo and ultimo.get("horario")) else 1

    # ---------------- CONSULTAS AUXILIARES PARA A INTERFACE ----------------

    def get_departamentos(self):
        docs = list(self.db.departamento.find({}, {"cod_depto": 1}).sort("cod_depto", 1))
        return [d["cod_depto"] for d in docs if d.get("cod_depto")] or ["DCOMP", "DMA", "DFI", "DECAT", "DEL"]

    def get_cursos(self):
        docs = list(self.db.curso.find({}).sort("idCurso", 1))
        if not docs:
            return ["1 - Ciência da Computação (Vespertino - São Cristóvão)"]
        return [
            f"{d.get('idCurso')} - {d.get('nome')} ({d.get('turno', '')} - {d.get('campus', '')})"
            for d in docs
        ]

    def get_semestres(self):
        docs = list(self.db.semestre.find({}).sort([("ano", -1), ("semestre", -1)]))
        if not docs:
            return ["2026.1", "2026.2", "2019.1", "2017.2"]
        return [f"{d['ano']}.{d['semestre']}" for d in docs]

    def get_disciplinas(self):
        docs = list(self.db.disciplina.find({}, {"cod_disc": 1, "nome": 1}).sort("cod_disc", 1))
        return [f"{d['cod_disc']} - {d.get('nome', '')}" for d in docs]

    # ---------------- LISTAGEM UNIFICADA E FILTROS ----------------

    def listar_registros(self, filtro="todos", termo=""):
        termo_norm = termo.strip().lower()
        itens = []

        deptos_map = {d["_id"]: d for d in self.db.departamento.find()}
        cursos_map = {c["_id"]: c for c in self.db.curso.find()}
        discs_map = {d["_id"]: d for d in self.db.disciplina.find()}
        turmas_map = {t["_id"]: t for t in self.db.turma.find()}
        profs_map = {p["_id"]: p for p in self.db.professor.find()}
        alunos_map = {e["_id"]: e for e in self.db.estudante.find()}

        # 1. PROFESSORES
        if filtro in ("todos", "professores"):
            for p in profs_map.values():
                usuario = p.get("usuario") or {}
                nome = usuario.get("nome", "Sem nome")
                cpf = str(usuario.get("cpf", ""))
                mat = str(p.get("mat_professor", ""))
                depto_doc = deptos_map.get(p.get("departamento"))
                cod_depto = depto_doc.get("cod_depto", "N/A") if depto_doc else "N/A"
                turmas_ids = p.get("turmas") or []

                cods_turmas = []
                for tid in turmas_ids:
                    t = turmas_map.get(tid)
                    if t:
                        d = discs_map.get(t.get("disciplina"))
                        cods_turmas.append(d.get("cod_disc", "?") if d else "?")

                turmas_txt = ", ".join(cods_turmas) if cods_turmas else "Nenhuma"
                label = f"[PROF] {nome}  |  Mat: {mat}  |  Depto: {cod_depto}  |  Turmas: {turmas_txt}"

                busca_blob = f"{nome} {cpf} {mat} {cod_depto} {p.get('formacao', '')} {turmas_txt}".lower()
                if not termo_norm or termo_norm in busca_blob:
                    itens.append({
                        "id": str(p["_id"]),
                        "tipo": "professor",
                        "label": label,
                        "sort_key": (0, nome.lower())
                    })

        # 2. ALUNOS
        if filtro in ("todos", "alunos"):
            for e in alunos_map.values():
                usuario = e.get("usuario") or {}
                nome = usuario.get("nome", "Sem nome")
                cpf = str(usuario.get("cpf", ""))
                mat = str(e.get("mat_estudante", ""))
                vinculo = e.get("vinculo") or {}
                curso_doc = cursos_map.get(vinculo.get("curso"))
                nome_curso = curso_doc.get("nome", "Sem curso") if curso_doc else "Sem curso"
                periodo = vinculo.get("periodo_atual", "-")
                mc = e.get("MC", 0.0)

                label = f"[ALUNO] {nome}  |  Mat: {mat}  |  {nome_curso}  |  Período: {periodo}º  |  MC: {mc}"
                busca_blob = f"{nome} {cpf} {mat} {nome_curso} {vinculo.get('status', '')}".lower()
                if not termo_norm or termo_norm in busca_blob:
                    itens.append({
                        "id": str(e["_id"]),
                        "tipo": "aluno",
                        "label": label,
                        "sort_key": (1, nome.lower())
                    })

        # 3. PROJETOS (PLANOS)
        if filtro in ("todos", "projetos"):
            for pl in self.db.plano.find():
                proj = pl.get("projeto") or {}
                id_proj = proj.get("id_projeto", "?")
                desc = proj.get("descricao", "Sem descrição")
                ano = pl.get("ano", "")
                prof_doc = profs_map.get(pl.get("professor"))
                aluno_doc = alunos_map.get(pl.get("estudante"))

                nome_prof = (prof_doc.get("usuario") or {}).get("nome", "N/A") if prof_doc else "N/A"
                nome_aluno = (aluno_doc.get("usuario") or {}).get("nome", "N/A") if aluno_doc else "N/A"
                mat_prof = prof_doc.get("mat_professor", "") if prof_doc else ""
                mat_aluno = aluno_doc.get("mat_estudante", "") if aluno_doc else ""

                resumo_desc = desc if len(desc) <= 34 else desc[:31] + "..."
                label = f"[PROJ #{id_proj}] {resumo_desc}  |  Prof: {nome_prof}  |  Aluno: {nome_aluno} ({ano})"
                busca_blob = f"{id_proj} {desc} {ano} {nome_prof} {mat_prof} {nome_aluno} {mat_aluno}".lower()
                if not termo_norm or termo_norm in busca_blob:
                    itens.append({
                        "id": str(pl["_id"]),
                        "tipo": "projeto",
                        "label": label,
                        "sort_key": (2, int(id_proj) if str(id_proj).isdigit() else 9999)
                    })

        itens.sort(key=lambda x: x["sort_key"])
        return itens

    # ---------------- AUXILIARES DE TURMA, ALOCAÇÃO E PRÉ-REQUISITO ----------------

    def _obter_ou_criar_semestre(self, semestre_str):
        partes = semestre_str.strip().split(".")
        if len(partes) != 2 or not partes[0].isdigit() or not partes[1].isdigit():
            raise ValueError("Semestre inválido. Use o formato AAAA.S (ex: 2026.1).")
        ano, sem = int(partes[0]), int(partes[1])
        doc = self.db.semestre.find_one({"ano": ano, "semestre": sem})
        if doc:
            return doc["_id"]
        res = self.db.semestre.insert_one({
            "ano": ano,
            "semestre": sem,
            "data_inicio": None,
            "data_fim": None
        })
        return res.inserted_id

    def _obter_ou_criar_turma_e_alocacao(self, cod_disc, num_turma, semestre_str, sala_desc="", horario_desc=""):
        disc = self.db.disciplina.find_one({"cod_disc": cod_disc.upper()})
        if not disc:
            raise ValueError(f"Disciplina '{cod_disc}' não encontrada na coleção disciplina.")

        sem_oid = self._obter_ou_criar_semestre(semestre_str)
        numero = int(num_turma) if str(num_turma).strip().isdigit() else 1

        turma = self.db.turma.find_one({
            "disciplina": disc["_id"],
            "numero": numero,
            "semestre": sem_oid
        })
        if turma:
            turma_oid = turma["_id"]
        else:
            res = self.db.turma.insert_one({
                "id_turma": self._proximo_id_turma(),
                "disciplina": disc["_id"],
                "numero": numero,
                "semestre": sem_oid
            })
            turma_oid = res.inserted_id

        sala_limpa = sala_desc.strip()
        horario_limpo = horario_desc.strip()
        if sala_limpa or horario_limpo:
            sala_final = sala_limpa or "A definir"
            horario_final = horario_limpo or "A definir"
            id_sala = self._resolver_id_sala(sala_final)
            id_horario = self._resolver_id_horario(horario_final)

            # Verifica choque de sala/horário no mesmo semestre (regra uq_alocacao)
            turmas_semestre = [t["_id"] for t in self.db.turma.find({"semestre": sem_oid}, {"_id": 1})]
            choque = self.db.alocacao.find_one({
                "turma": {"$in": turmas_semestre, "$ne": turma_oid},
                "sala.id_sala": id_sala,
                "horario.id_horario": id_horario
            })
            if choque:
                raise ValueError(f"Conflito de alocação: a sala '{sala_final}' já está ocupada em '{horario_final}'.")

            self.db.alocacao.update_one(
                {"turma": turma_oid},
                {
                    "$set": {
                        "turma": turma_oid,
                        "sala": {"id_sala": id_sala, "descricao": sala_final},
                        "horario": {"id_horario": id_horario, "dia": horario_final, "slot": 1}
                    }
                },
                upsert=True
            )

        return turma_oid

    def _resolver_turmas_aluno(self, turmas_input):
        """
        Recebe lista de tuplas (cod_disc_ou_label, nota_str).
        Valida existência da disciplina, pré-requisito e calcula MC.
        """
        disciplinas_info = []

        for raw_disc, nota_str in turmas_input:
            cod = raw_disc.split("-")[0].strip().upper()
            disc = self.db.disciplina.find_one({"cod_disc": cod})
            if not disc:
                raise ValueError(f"Disciplina '{cod}' não encontrada no banco.")

            nota_val = None
            if str(nota_str).strip() != "":
                try:
                    nota_val = float(str(nota_str).replace(",", "."))
                except ValueError:
                    raise ValueError(f"Nota inválida para '{cod}': {nota_str}")
                if not (0.0 <= nota_val <= 10.0):
                    raise ValueError(f"A nota de '{cod}' deve estar entre 0 e 10.")

            disciplinas_info.append((disc, nota_val))

        # Validação de pré-requisito
        for disc, _ in disciplinas_info:
            pre_req_oid = disc.get("pre_req")
            if pre_req_oid:
                pre_doc = self.db.disciplina.find_one({"_id": pre_req_oid})
                if pre_doc:
                    aprovado_no_pre = any(
                        d["_id"] == pre_req_oid and (n is not None and n >= 5.0)
                        for d, n in disciplinas_info
                    )
                    if not aprovado_no_pre:
                        raise ValueError(
                            f"Pré-requisito não atendido para {disc['cod_disc']} ({disc['nome']}): "
                            f"é necessário aprovação (nota >= 5.0) em {pre_doc['cod_disc']} ({pre_doc['nome']})."
                        )

        sem_atual = self.db.semestre.find_one(sort=[("ano", -1), ("semestre", -1)])
        sem_oid = sem_atual["_id"] if sem_atual else self._obter_ou_criar_semestre("2026.1")

        turmas_embed = []
        soma_notas = 0.0
        soma_pesos = 0

        for disc, nota_val in disciplinas_info:
            turma = self.db.turma.find_one({"disciplina": disc["_id"]}, sort=[("id_turma", -1)])
            if not turma:
                res = self.db.turma.insert_one({
                    "id_turma": self._proximo_id_turma(),
                    "disciplina": disc["_id"],
                    "numero": 1,
                    "semestre": sem_oid
                })
                turma_oid = res.inserted_id
            else:
                turma_oid = turma["_id"]

            turmas_embed.append({
                "turma": turma_oid,
                "nota": nota_val
            })

            if nota_val is not None:
                creditos = int(disc.get("creditos") or 4)
                soma_notas += nota_val * creditos
                soma_pesos += creditos

        mc = round(soma_notas / soma_pesos, 2) if soma_pesos > 0 else 0.0
        return turmas_embed, mc

    # ---------------- CRUD: PROFESSOR ----------------

    def add_professor(self, dados):
        nome = dados["nome"].strip()
        cpf_str = dados["cpf"].strip()
        mat = dados["mat"].strip().upper()
        email = dados["email"].strip()
        cod_depto = dados["depto"].strip().upper()
        formacao = dados["formacao"]
        jornada = dados["jornada"]
        salario_str = dados["salario"].strip()
        is_chefe = bool(dados["chefe"])
        cod_disc = dados["cod_disc"].strip().upper()
        num_turma = dados["num_turma"].strip()
        semestre = dados["semestre"].strip()
        sala = dados["sala"].strip()
        horario = dados["horario"].strip()

        if not all([nome, cpf_str, mat, salario_str]):
            raise ValueError("Preencha Nome, CPF, Matrícula e Salário do professor.")
        if not cpf_str.isdigit():
            raise ValueError("O CPF deve conter apenas números.")

        try:
            salario = float(salario_str.replace(",", "."))
        except ValueError:
            raise ValueError("Salário inválido.")

        if self.db.professor.find_one({"mat_professor": mat}):
            raise ValueError(f"Matrícula '{mat}' já cadastrada para outro professor.")
        if self.db.professor.find_one({"usuario.cpf": cpf_str}) or self.db.estudante.find_one({"usuario.cpf": cpf_str}):
            raise ValueError(f"CPF '{cpf_str}' já cadastrado no sistema.")

        depto_doc = self.db.departamento.find_one({"cod_depto": cod_depto})
        if not depto_doc:
            raise ValueError(f"Departamento '{cod_depto}' não encontrado.")

        turmas_oids = []
        if cod_disc:
            t_oid = self._obter_ou_criar_turma_e_alocacao(cod_disc, num_turma, semestre, sala, horario)
            turmas_oids.append(t_oid)

        doc = {
            "mat_professor": mat,
            "usuario": {
                "cpf": cpf_str,
                "nome": nome,
                "data_nascimento": None,
                "email": [email] if email else [],
                "telefone": [],
                "login": mat.lower(),
                "senha": f"s_{mat.lower()}"
            },
            "departamento": depto_doc["_id"],
            "formacao": formacao,
            "data_admissao": datetime.now(),
            "tipo_jornada_trabalho": jornada,
            "salario": salario,
            "turmas": turmas_oids
        }

        res = self.db.professor.insert_one(doc)
        if is_chefe:
            self.db.departamento.update_one(
                {"_id": depto_doc["_id"]},
                {"$set": {"chefe": res.inserted_id}}
            )

    def get_professor_para_edicao(self, doc_id):
        p = self.db.professor.find_one({"_id": ObjectId(doc_id)})
        if not p:
            raise ValueError("Professor não encontrado.")
        usuario = p.get("usuario") or {}
        depto_doc = self.db.departamento.find_one({"_id": p.get("departamento")})
        cod_depto = depto_doc["cod_depto"] if depto_doc else "DCOMP"
        is_chefe = bool(depto_doc and depto_doc.get("chefe") == p["_id"])

        cod_disc, num_turma, sem_str, sala, horario = "", "", "2026.1", "", ""
        turmas = p.get("turmas") or []
        if turmas:
            t = self.db.turma.find_one({"_id": turmas[-1]})
            if t:
                num_turma = str(t.get("numero", 1))
                d = self.db.disciplina.find_one({"_id": t.get("disciplina")})
                if d:
                    cod_disc = d.get("cod_disc", "")
                s = self.db.semestre.find_one({"_id": t.get("semestre")})
                if s:
                    sem_str = f"{s['ano']}.{s['semestre']}"
                aloc = self.db.alocacao.find_one({"turma": t["_id"]})
                if aloc:
                    sala = (aloc.get("sala") or {}).get("descricao", "")
                    horario = (aloc.get("horario") or {}).get("dia", "")

        emails = usuario.get("email") or []
        return {
            "nome": usuario.get("nome", ""),
            "cpf": str(usuario.get("cpf", "")),
            "mat": p.get("mat_professor", ""),
            "email": emails[0] if emails else "",
            "depto": cod_depto,
            "formacao": p.get("formacao", "Doutorado"),
            "jornada": p.get("tipo_jornada_trabalho", "DE"),
            "salario": str(p.get("salario", "")),
            "chefe": is_chefe,
            "cod_disc": cod_disc,
            "num_turma": num_turma,
            "semestre": sem_str,
            "sala": sala,
            "horario": horario
        }

    def update_professor(self, doc_id, dados):
        oid = ObjectId(doc_id)
        p_atual = self.db.professor.find_one({"_id": oid})
        if not p_atual:
            raise ValueError("Professor não encontrado.")

        nome = dados["nome"].strip()
        cpf_str = dados["cpf"].strip()
        mat = dados["mat"].strip().upper()
        email = dados["email"].strip()
        cod_depto = dados["depto"].strip().upper()
        formacao = dados["formacao"]
        jornada = dados["jornada"]
        salario_str = dados["salario"].strip()
        is_chefe = bool(dados["chefe"])
        cod_disc = dados["cod_disc"].strip().upper()
        num_turma = dados["num_turma"].strip()
        semestre = dados["semestre"].strip()
        sala = dados["sala"].strip()
        horario = dados["horario"].strip()

        if not all([nome, cpf_str, mat, salario_str]):
            raise ValueError("Preencha Nome, CPF, Matrícula e Salário.")
        if not cpf_str.isdigit():
            raise ValueError("O CPF deve conter apenas números.")

        salario = float(salario_str.replace(",", "."))

        if self.db.professor.find_one({"mat_professor": mat, "_id": {"$ne": oid}}):
            raise ValueError(f"Matrícula '{mat}' já está em uso.")
        if self.db.professor.find_one({"usuario.cpf": cpf_str, "_id": {"$ne": oid}}) or self.db.estudante.find_one({"usuario.cpf": cpf_str}):
            raise ValueError(f"CPF '{cpf_str}' já está em uso.")

        depto_doc = self.db.departamento.find_one({"cod_depto": cod_depto})
        if not depto_doc:
            raise ValueError(f"Departamento '{cod_depto}' não encontrado.")

        turmas_oids = list(p_atual.get("turmas") or [])
        if cod_disc:
            t_oid = self._obter_ou_criar_turma_e_alocacao(cod_disc, num_turma, semestre, sala, horario)
            if t_oid not in turmas_oids:
                turmas_oids.append(t_oid)

        self.db.professor.update_one(
            {"_id": oid},
            {
                "$set": {
                    "mat_professor": mat,
                    "usuario.nome": nome,
                    "usuario.cpf": cpf_str,
                    "usuario.email": [email] if email else [],
                    "usuario.login": mat.lower(),
                    "departamento": depto_doc["_id"],
                    "formacao": formacao,
                    "tipo_jornada_trabalho": jornada,
                    "salario": salario,
                    "turmas": turmas_oids
                }
            }
        )

        if is_chefe:
            self.db.departamento.update_one({"_id": depto_doc["_id"]}, {"$set": {"chefe": oid}})
        else:
            self.db.departamento.update_many({"chefe": oid}, {"$set": {"chefe": None}})

    # ---------------- CRUD: ALUNO ----------------

    def _extrair_id_curso(self, curso_label):
        parte_id = curso_label.split("-")[0].strip()
        if parte_id.isdigit():
            c = self.db.curso.find_one({"idCurso": int(parte_id)})
            if c:
                return c["_id"]
        c = self.db.curso.find_one({"nome": curso_label.strip()})
        if c:
            return c["_id"]
        raise ValueError(f"Curso '{curso_label}' não encontrado na coleção curso.")

    def add_aluno(self, dados):
        nome = dados["nome"].strip()
        cpf_str = dados["cpf"].strip()
        mat = dados["mat"].strip().upper()
        ano_ing_str = dados["ano_ingresso"].strip()
        curso_label = dados["curso"]
        periodo_str = str(dados["periodo"]).strip()
        status = dados["status"]
        turmas_input = dados["turmas"]

        if not all([nome, cpf_str, mat, ano_ing_str]):
            raise ValueError("Preencha Nome, CPF, Matrícula e Ano de Ingresso do aluno.")
        if not cpf_str.isdigit():
            raise ValueError("O CPF deve conter apenas números.")
        if not ano_ing_str.isdigit():
            raise ValueError("Ano de ingresso inválido.")
        if not periodo_str.isdigit() or not (1 <= int(periodo_str) <= 15):
            raise ValueError("O semestre/período atual do aluno deve ser um número inteiro de 1 até 15.")

        periodo = int(periodo_str)
        ano_ingresso = int(ano_ing_str)

        if self.db.estudante.find_one({"mat_estudante": mat}):
            raise ValueError(f"Matrícula '{mat}' já cadastrada para outro estudante.")
        if self.db.estudante.find_one({"usuario.cpf": cpf_str}) or self.db.professor.find_one({"usuario.cpf": cpf_str}):
            raise ValueError(f"CPF '{cpf_str}' já cadastrado no sistema.")

        curso_oid = self._extrair_id_curso(curso_label)
        turmas_embed, mc = self._resolver_turmas_aluno(turmas_input)

        doc = {
            "mat_estudante": mat,
            "usuario": {
                "cpf": cpf_str,
                "nome": nome,
                "data_nascimento": None,
                "email": [],
                "telefone": [],
                "login": mat.lower(),
                "senha": f"s_{mat.lower()}"
            },
            "MC": mc,
            "ano_ingresso": ano_ingresso,
            "vinculo": {
                "idVinculo": self._proximo_id_vinculo(),
                "curso": curso_oid,
                "data_entrada": datetime.now(),
                "status": status,
                "data_saida": None,
                "periodo_atual": periodo
            },
            "turmas": turmas_embed
        }

        self.db.estudante.insert_one(doc)

    def get_aluno_para_edicao(self, doc_id):
        e = self.db.estudante.find_one({"_id": ObjectId(doc_id)})
        if not e:
            raise ValueError("Estudante não encontrado.")
        usuario = e.get("usuario") or {}
        vinculo = e.get("vinculo") or {}
        curso_doc = self.db.curso.find_one({"_id": vinculo.get("curso")})
        curso_str = (
            f"{curso_doc.get('idCurso')} - {curso_doc.get('nome')} ({curso_doc.get('turno', '')} - {curso_doc.get('campus', '')})"
            if curso_doc else ""
        )

        turmas_lista = []
        for item in (e.get("turmas") or []):
            t = self.db.turma.find_one({"_id": item.get("turma")})
            if t:
                d = self.db.disciplina.find_one({"_id": t.get("disciplina")})
                cod = d["cod_disc"] if d else "?"
                nota = "" if item.get("nota") is None else str(item.get("nota"))
                turmas_lista.append((cod, nota))

        return {
            "nome": usuario.get("nome", ""),
            "cpf": str(usuario.get("cpf", "")),
            "mat": e.get("mat_estudante", ""),
            "ano_ingresso": str(e.get("ano_ingresso", "")),
            "curso": curso_str,
            "periodo": int(vinculo.get("periodo_atual") or 1),
            "status": vinculo.get("status", "Ativo"),
            "turmas": turmas_lista
        }

    def update_aluno(self, doc_id, dados):
        oid = ObjectId(doc_id)
        e_atual = self.db.estudante.find_one({"_id": oid})
        if not e_atual:
            raise ValueError("Estudante não encontrado.")

        nome = dados["nome"].strip()
        cpf_str = dados["cpf"].strip()
        mat = dados["mat"].strip().upper()
        ano_ing_str = dados["ano_ingresso"].strip()
        curso_label = dados["curso"]
        periodo_str = str(dados["periodo"]).strip()
        status = dados["status"]
        turmas_input = dados["turmas"]

        if not all([nome, cpf_str, mat, ano_ing_str]):
            raise ValueError("Preencha Nome, CPF, Matrícula e Ano de Ingresso.")
        if not cpf_str.isdigit():
            raise ValueError("O CPF deve conter apenas números.")
        if not periodo_str.isdigit() or not (1 <= int(periodo_str) <= 15):
            raise ValueError("O semestre/período atual do aluno deve estar entre 1 e 15.")

        if self.db.estudante.find_one({"mat_estudante": mat, "_id": {"$ne": oid}}):
            raise ValueError(f"Matrícula '{mat}' já está em uso.")
        if self.db.estudante.find_one({"usuario.cpf": cpf_str, "_id": {"$ne": oid}}) or self.db.professor.find_one({"usuario.cpf": cpf_str}):
            raise ValueError(f"CPF '{cpf_str}' já está em uso.")

        curso_oid = self._extrair_id_curso(curso_label)
        turmas_embed, mc = self._resolver_turmas_aluno(turmas_input)

        vinculo_atual = e_atual.get("vinculo") or {}
        id_vinculo = vinculo_atual.get("idVinculo") or self._proximo_id_vinculo()

        self.db.estudante.update_one(
            {"_id": oid},
            {
                "$set": {
                    "mat_estudante": mat,
                    "usuario.nome": nome,
                    "usuario.cpf": cpf_str,
                    "usuario.login": mat.lower(),
                    "ano_ingresso": int(ano_ing_str),
                    "MC": mc,
                    "vinculo": {
                        "idVinculo": int(id_vinculo),
                        "curso": curso_oid,
                        "data_entrada": vinculo_atual.get("data_entrada") or datetime.now(),
                        "status": status,
                        "data_saida": vinculo_atual.get("data_saida"),
                        "periodo_atual": int(periodo_str)
                    },
                    "turmas": turmas_embed
                }
            }
        )

    # ---------------- CRUD: PROJETO (PLANO) ----------------

    def add_projeto(self, dados):
        mat_prof = dados["mat_prof"].strip().upper()
        mat_aluno = dados["mat_aluno"].strip().upper()
        ano_str = dados["ano"].strip()
        id_proj_str = dados["id_projeto"].strip()
        descricao = dados["descricao"].strip()

        if not all([mat_prof, mat_aluno, ano_str, id_proj_str, descricao]):
            raise ValueError("Preencha todos os campos do plano e projeto.")
        if not ano_str.isdigit() or not id_proj_str.isdigit():
            raise ValueError("Ano e ID do Projeto devem conter apenas números.")

        prof = self.db.professor.find_one({"mat_professor": mat_prof})
        if not prof:
            raise ValueError(f"Professor com matrícula '{mat_prof}' não encontrado.")

        aluno = self.db.estudante.find_one({"mat_estudante": mat_aluno})
        if not aluno:
            raise ValueError(f"Estudante com matrícula '{mat_aluno}' não encontrado.")

        ano = int(ano_str)
        if self.db.plano.find_one({"estudante": aluno["_id"], "ano": ano}):
            raise ValueError(f"O estudante '{mat_aluno}' já possui um plano cadastrado no ano {ano}.")

        self.db.plano.insert_one({
            "estudante": aluno["_id"],
            "professor": prof["_id"],
            "ano": ano,
            "projeto": {
                "id_projeto": int(id_proj_str),
                "descricao": descricao
            }
        })

    def get_projeto_para_edicao(self, doc_id):
        pl = self.db.plano.find_one({"_id": ObjectId(doc_id)})
        if not pl:
            raise ValueError("Plano/Projeto não encontrado.")
        prof = self.db.professor.find_one({"_id": pl.get("professor")})
        aluno = self.db.estudante.find_one({"_id": pl.get("estudante")})
        proj = pl.get("projeto") or {}
        return {
            "mat_prof": prof["mat_professor"] if prof else "",
            "mat_aluno": aluno["mat_estudante"] if aluno else "",
            "ano": str(pl.get("ano", "")),
            "id_projeto": str(proj.get("id_projeto", "")),
            "descricao": proj.get("descricao", "")
        }

    def update_projeto(self, doc_id, dados):
        oid = ObjectId(doc_id)
        mat_prof = dados["mat_prof"].strip().upper()
        mat_aluno = dados["mat_aluno"].strip().upper()
        ano_str = dados["ano"].strip()
        id_proj_str = dados["id_projeto"].strip()
        descricao = dados["descricao"].strip()

        if not all([mat_prof, mat_aluno, ano_str, id_proj_str, descricao]):
            raise ValueError("Preencha todos os campos do plano e projeto.")
        if not ano_str.isdigit() or not id_proj_str.isdigit():
            raise ValueError("Ano e ID do Projeto devem conter apenas números.")

        prof = self.db.professor.find_one({"mat_professor": mat_prof})
        if not prof:
            raise ValueError(f"Professor '{mat_prof}' não encontrado.")
        aluno = self.db.estudante.find_one({"mat_estudante": mat_aluno})
        if not aluno:
            raise ValueError(f"Estudante '{mat_aluno}' não encontrado.")

        ano = int(ano_str)
        if self.db.plano.find_one({"estudante": aluno["_id"], "ano": ano, "_id": {"$ne": oid}}):
            raise ValueError(f"O estudante '{mat_aluno}' já possui outro plano no ano {ano}.")

        self.db.plano.update_one(
            {"_id": oid},
            {
                "$set": {
                    "estudante": aluno["_id"],
                    "professor": prof["_id"],
                    "ano": ano,
                    "projeto": {
                        "id_projeto": int(id_proj_str),
                        "descricao": descricao
                    }
                }
            }
        )

    # ---------------- REMOÇÃO E CONSULTA DETALHADA ----------------

    def delete_registro(self, tipo, doc_id):
        oid = ObjectId(doc_id)
        if tipo == "professor":
            self.db.departamento.update_many({"chefe": oid}, {"$set": {"chefe": None}})
            self.db.plano.delete_many({"professor": oid})
            res = self.db.professor.delete_one({"_id": oid})
            if res.deleted_count == 0:
                raise ValueError("Professor não encontrado.")
        elif tipo == "aluno":
            self.db.plano.delete_many({"estudante": oid})
            res = self.db.estudante.delete_one({"_id": oid})
            if res.deleted_count == 0:
                raise ValueError("Estudante não encontrado.")
        elif tipo == "projeto":
            res = self.db.plano.delete_one({"_id": oid})
            if res.deleted_count == 0:
                raise ValueError("Plano/Projeto não encontrado.")

    def get_detalhes(self, tipo, doc_id):
        oid = ObjectId(doc_id)

        if tipo == "professor":
            p = self.db.professor.find_one({"_id": oid})
            if not p:
                raise ValueError("Professor não encontrado.")
            u = p.get("usuario") or {}
            depto = self.db.departamento.find_one({"_id": p.get("departamento")})
            depto_txt = f"{depto['cod_depto']} - {depto['nome']}" if depto else "N/A"
            if depto and depto.get("chefe") == oid:
                depto_txt += " (CHEFE DO DEPTO)"

            linhas_turmas = []
            for tid in (p.get("turmas") or []):
                t = self.db.turma.find_one({"_id": tid})
                if t:
                    d = self.db.disciplina.find_one({"_id": t.get("disciplina")})
                    s = self.db.semestre.find_one({"_id": t.get("semestre")})
                    aloc = self.db.alocacao.find_one({"turma": tid})
                    disc_txt = f"{d['cod_disc']} ({d['nome']})" if d else "Disciplina ?"
                    sem_txt = f"{s['ano']}.{s['semestre']}" if s else "?"
                    aloc_txt = ""
                    if aloc:
                        sala = (aloc.get("sala") or {}).get("descricao", "")
                        hor = (aloc.get("horario") or {}).get("dia", "")
                        aloc_txt = f" | Sala: {sala} ({hor})"
                    linhas_turmas.append(f"  • Turma {t.get('numero', 1)} - {disc_txt} [{sem_txt}]{aloc_txt}")

            linhas_proj = []
            for pl in self.db.plano.find({"professor": oid}):
                al = self.db.estudante.find_one({"_id": pl.get("estudante")})
                al_nome = (al.get("usuario") or {}).get("nome", "N/A") if al else "N/A"
                proj = pl.get("projeto") or {}
                linhas_proj.append(f"  • [{pl.get('ano')}] #{proj.get('id_projeto')}: {proj.get('descricao')} (Aluno: {al_nome})")

            return (
                f"=== DADOS DO PROFESSOR ===\n"
                f"Nome: {u.get('nome', 'N/A')}\n"
                f"CPF: {u.get('cpf', 'N/A')}\n"
                f"Matrícula: {p.get('mat_professor', 'N/A')}\n"
                f"E-mail: {', '.join(u.get('email') or []) or 'Não informado'}\n"
                f"Departamento: {depto_txt}\n"
                f"Formação: {p.get('formacao', 'N/A')} | Jornada: {p.get('tipo_jornada_trabalho', 'N/A')}\n"
                f"Salário: R$ {p.get('salario', 0.0):.2f}\n\n"
                f"Turmas Lecionadas:\n" + ("\n".join(linhas_turmas) if linhas_turmas else "  Nenhuma turma vinculada.") + "\n\n"
                f"Orientações / Projetos:\n" + ("\n".join(linhas_proj) if linhas_proj else "  Nenhum projeto orientado.")
            )

        if tipo == "aluno":
            e = self.db.estudante.find_one({"_id": oid})
            if not e:
                raise ValueError("Estudante não encontrado.")
            u = e.get("usuario") or {}
            v = e.get("vinculo") or {}
            curso = self.db.curso.find_one({"_id": v.get("curso")})
            curso_txt = f"{curso['nome']} ({curso.get('turno', '')} - {curso.get('campus', '')})" if curso else "N/A"

            linhas_disc = []
            total_creditos = 0
            for item in (e.get("turmas") or []):
                t = self.db.turma.find_one({"_id": item.get("turma")})
                if t:
                    d = self.db.disciplina.find_one({"_id": t.get("disciplina")})
                    cred = int(d.get("creditos") or 0) if d else 0
                    total_creditos += cred
                    disc_txt = f"{d['cod_disc']} - {d['nome']} ({cred} créd.)" if d else "Disciplina ?"
                    nota = item.get("nota")
                    nota_txt = f"{nota:.1f}" if nota is not None else "Em curso"
                    linhas_disc.append(f"  • {disc_txt} | Nota: {nota_txt}")

            linhas_proj = []
            for pl in self.db.plano.find({"estudante": oid}):
                pr = self.db.professor.find_one({"_id": pl.get("professor")})
                pr_nome = (pr.get("usuario") or {}).get("nome", "N/A") if pr else "N/A"
                proj = pl.get("projeto") or {}
                linhas_proj.append(f"  • [{pl.get('ano')}] #{proj.get('id_projeto')}: {proj.get('descricao')} (Orientador: {pr_nome})")

            return (
                f"=== DADOS DO ESTUDANTE ===\n"
                f"Nome: {u.get('nome', 'N/A')}\n"
                f"CPF: {u.get('cpf', 'N/A')}\n"
                f"Matrícula: {e.get('mat_estudante', 'N/A')}\n"
                f"Ano de Ingresso: {e.get('ano_ingresso', 'N/A')}\n"
                f"Curso: {curso_txt}\n"
                f"Período Atual: {v.get('periodo_atual', '-')}º  |  Status: {v.get('status', 'N/A')}\n"
                f"Média de Conclusão (MC): {e.get('MC', 0.0)}  |  Créditos Totais: {total_creditos}\n\n"
                f"Disciplinas Matriculadas:\n" + ("\n".join(linhas_disc) if linhas_disc else "  Nenhuma disciplina.") + "\n\n"
                f"Planos / Projetos:\n" + ("\n".join(linhas_proj) if linhas_proj else "  Nenhum projeto vinculado.")
            )

        if tipo == "projeto":
            pl = self.db.plano.find_one({"_id": oid})
            if not pl:
                raise ValueError("Projeto não encontrado.")
            proj = pl.get("projeto") or {}
            pr = self.db.professor.find_one({"_id": pl.get("professor")})
            al = self.db.estudante.find_one({"_id": pl.get("estudante")})
            pr_nome = (pr.get("usuario") or {}).get("nome", "N/A") if pr else "N/A"
            al_nome = (al.get("usuario") or {}).get("nome", "N/A") if al else "N/A"

            return (
                f"=== DETALHES DO PLANO E PROJETO ===\n"
                f"ID do Projeto: #{proj.get('id_projeto', 'N/A')}\n"
                f"Ano do Plano: {pl.get('ano', 'N/A')}\n"
                f"Descrição:\n  {proj.get('descricao', 'N/A')}\n\n"
                f"Professor Orientador: {pr_nome} (Mat: {pr.get('mat_professor', 'N/A') if pr else 'N/A'})\n"
                f"Estudante Orientado: {al_nome} (Mat: {al.get('mat_estudante', 'N/A') if al else 'N/A'})"
            )

        raise ValueError("Tipo de registro desconhecido.")
