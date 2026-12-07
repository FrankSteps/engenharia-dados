from tkinter import *
from PIL import ImageTk, Image
import src.logic as logic
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets" / "images"


class mainInterface:
    ''' Classe da tela inicial '''

    def __init__(self, interSQL, interNOSQL):

        self.root = Tk()
        self.root.title("UNIVERSIDADATA - Dados acadêmicos")
        self.root.geometry("1280x720")
        self.root.configure(bg='#1A1A1A')

        # Imagem da logo
        self.logo = Image.open(ASSETS_DIR / "Image.png")
        self.logo = ImageTk.PhotoImage(self.logo.resize((300, 65)))

        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)

        # -- Frames de margem --
        self.topFrame = Frame(self.root, width=300, height=120)
        self.topFrame.configure(bg='#1A1A1A')
        self.topFrame.grid(column=1, row=0)

        self.mainFrame = Frame(self.root, width=900, height=680)
        self.mainFrame.grid(column=1, row=1)
        self.mainFrame.grid_propagate(False)

        self.bottomFrame = Frame(self.root, width=300, height=120)
        self.bottomFrame.grid(column=1, row=2)
        self.bottomFrame.configure(bg='#1A1A1A')

        # Label para a imagem
        self.imgLabel = Label(self.mainFrame, image=self.logo)
        self.imgLabel.pack(side='top', fill="x", pady=(200, 0))

        # Botões
        self.buttonSQL = Button(
            self.mainFrame,
            text='PROFESSORES (DCOMP)',
            height=4,
            width=30,
            command=lambda: self.postgre_win(interSQL)
        )
        self.buttonNOSQL = Button(
            self.mainFrame,
            text='PROFESSORES E ALUNOS',
            height=4,
            width=30,
            command=lambda: self.mongodb_win(interNOSQL)
        )

        self.buttonSQL.pack(side='top', pady=(40, 0))
        self.buttonNOSQL.pack(side='top')

        self.root.mainloop()

    def postgre_win(self, intSQL):
        intSQL()

    def mongodb_win(self, intNOSQL):
        intNOSQL()


class PostgreInterface:
    ''' Classe para a interface de interação com postgre '''

    COD_LIST = [
        "COMP0496", "COMP0504", "COMP0409", "COMP0478", "COMP0512",
        "COMP0481", "COMP0497", "COMP0502", "COMP0506", "COMP0514",
        "COMP0415", "COMP0498", "COMP0503", "COMP0391", "COMP0397",
        "COMP0432", "COMP0461", "COMP0472", "COMP0443", "COMP0470",
        "COMP0284", "COMP0392", "COMP0399", "COMP0402", "COMP0403",
        "COMP0404", "COMP0406", "COMP0408", "COMP0410", "COMP0411",
        "COMP0414", "COMP0417", "COMP0418", "COMP0420", "COMP0422",
        "COMP0429", "COMP0430", "COMP0431", "COMP0434", "COMP0435",
        "COMP0436", "COMP0437", "COMP0441", "COMP0442", "COMP0444",
        "COMP0445", "COMP0449", "COMP0450", "COMP0451", "COMP0453",
        "COMP0454", "COMP0456", "COMP0457", "COMP0460", "COMP0464",
        "COMP0465", "COMP0466", "COMP0467", "COMP0469", "COMP0473",
        "COMP0474", "COMP0475", "COMP0477", "COMP0479", "COMP0499",
        "COMP0500", "COMP0501", "COMP0508", "COMP0509", "COMP0510",
        "COMP0511", "COMP0513", "COMP0516", "COMP0515", "COMP0517",
        "COMP0526", "COMP0291", "COMP0292", "COMP0518", "COMP0519",
        "COMP0520", "COMP0521", "COMP0522", "COMP0523", "COMP0524",
        "COMP0525", "COMP0527", "COMP0528", "COMP0529", "COMP0530",
        "COMP0531", "COMP0532"
    ]

    def __init__(self):
        self.window = Toplevel(bg="#272727")
        self.window.geometry('1128x896')
        self.window.title("SQL - MANIPULE DADOS DOS PROFESSORES")
        self.sql_logic = logic.SQL()
        self.window.protocol("WM_DELETE_WINDOW", self.fechar_janela)
        self.window.bind("<Button-1>", self._desfocar_busca, add="+")

        ### Imagens ###
        self.addIMG = Image.open(ASSETS_DIR / "plus.png")
        self.addIMG = ImageTk.PhotoImage(self.addIMG.resize((30, 30)))

        self.delIMG = Image.open(ASSETS_DIR / "delete.png")
        self.delIMG = ImageTk.PhotoImage(self.delIMG.resize((30, 30)))

        self.editIMG = Image.open(ASSETS_DIR / "edit.png")
        self.editIMG = ImageTk.PhotoImage(self.editIMG.resize((30, 30)))

        self.consultIMG = Image.open(ASSETS_DIR / "file.png")
        self.consultIMG = ImageTk.PhotoImage(self.consultIMG.resize((30, 30)))

        self.window.columnconfigure(0, weight=1)
        self.window.columnconfigure(4, weight=1)
        self.window.rowconfigure(3, weight=1)

        #### TODOS OS FRAMES ####
        self.invisibleFrame1 = Frame(self.window)
        self.invisibleFrame2 = Frame(self.window)

        self.optionsBar = Frame(
            self.window,
            width=200,
            height=680,
            relief='ridge',
            borderwidth=3
        )

        self.infoDisplay = Frame(
            self.window,
            width=700,
            height=680,
            relief='solid',
            borderwidth=3
        )

        self.ctrlFrame = Frame(self.window, width=0, height=0)

        self.invisibleFrame1.grid(column=0, row=3)
        self.invisibleFrame2.grid(column=4, row=3)
        self.optionsBar.grid(column=1, row=3)
        self.infoDisplay.grid(column=2, row=3)
        self.ctrlFrame.grid(column=3, row=3)
        self.optionsBar.pack_propagate(False)
        self.infoDisplay.pack_propagate(False)
        self.ctrlFrame.pack_propagate(False)

        ### OptionsBar - Buttons ###
        self.btADD = Button(self.optionsBar, text=" ADICIONAR", height=40, command=self.add_window, image=self.addIMG, compound='left')
        self.btREMOVE = Button(self.optionsBar, text=" REMOVER", height=40, command=self.remove_professor, image=self.delIMG, compound='left')
        self.btEDITAR = Button(self.optionsBar, text=" EDITAR", height=40, command=self.edit_window, image=self.editIMG, compound='left')
        self.btCONSULTAR = Button(self.optionsBar, text=" CONSULTAR", height=40, command=self.consultar_professor, image=self.consultIMG, compound='left')

        self.btADD.pack(side='top', fill='x', pady=(80, 195))
        self.btREMOVE.pack(side='top', fill='x')
        self.btEDITAR.pack(side='top', fill='x', pady=25)
        self.btCONSULTAR.pack(side='top', fill='x')

        ### infoDisplay - Details ###
        search_frame = Frame(self.infoDisplay)
        search_frame.pack(side='top', anchor='w', pady=(100, 0), padx=(73, 0))

        self.searchBar = Entry(search_frame, width=30)
        self.searchBar.pack(side='left')
        self.searchBar.bind('<Return>', lambda e: self.buscar_por_texto())
        self.searchBar.bind('<KeyRelease>', self.ao_digitar_busca)

        self.btLimparBusca = Button(search_frame, text="✕", width=2, command=self.limpar_busca)
        self.btLimparBusca.pack(side='left', padx=(4, 0))

        self.OptionsDisplay = Frame(
            self.infoDisplay,
            width=550,
            height=450,
            relief='sunken',
            borderwidth=4
        )
        self.OptionsDisplay.pack(side='top')
        self.OptionsDisplay.pack_propagate(False)

        #### Scrollbar para o OptionsDisplay ####
        canvas_opt = Canvas(self.OptionsDisplay)
        canvas_opt.pack(side='left', fill='both', expand=True)

        scrollbar_opt = Scrollbar(self.OptionsDisplay, orient='vertical', command=canvas_opt.yview)
        scrollbar_opt.pack(side='right', fill='y')

        canvas_opt.configure(yscrollcommand=scrollbar_opt.set)

        self.supportOptions = Frame(canvas_opt)
        canvas_opt.create_window((0, 0), window=self.supportOptions, anchor="nw")

        self.supportOptions.bind(
            '<Configure>',
            lambda e: canvas_opt.configure(scrollregion=canvas_opt.bbox("all"))
        )

        self.prof_selecionado = StringVar(value="")
        self.datasList = []
        self.filtro_ativo = False
        self.refresh()

    def fechar_janela(self):
        self.sql_logic.fechar_conexao()
        self.window.destroy()

    def _desfocar_busca(self, event):
        if not isinstance(event.widget, Entry):
            self.window.focus_set()

    def ao_digitar_busca(self, event):
        if not self.searchBar.get().strip() and self.filtro_ativo:
            self.filtro_ativo = False
            self.refresh()

    def limpar_busca(self):
        self.searchBar.delete(0, END)
        self.filtro_ativo = False
        self.window.focus_set()
        self.refresh()

    def buscar_por_texto(self):
        termo = self.searchBar.get().strip()
        if not termo:
            self.filtro_ativo = False
            self.refresh()
            return

        try:
            resultados = self.sql_logic.consult(termo)
            self.filtro_ativo = True
            self.refresh(resultados)
            if not resultados:
                self.show_popup("Nenhum professor encontrado para essa busca.")
        except Exception as erro:
            self.show_popup(f"Erro na consulta:\n{erro}")

    def _montar_formulario(self, popup, titulo, callback_confirmar):
        popup.geometry("960x600")
        popup.columnconfigure(1, weight=1)
        popup.rowconfigure(1, weight=1)

        frame_top = Frame(popup)
        frame_top.grid(column=1, row=0)

        prof_frame = Frame(popup, width=640, height=599, relief='solid', borderwidth=3)
        prof_frame.pack_propagate(False)
        prof_frame.grid(column=1, row=1, sticky="ns")

        frame_bottom = Frame(popup)
        frame_bottom.grid(column=1, row=2)

        canvas = Canvas(prof_frame)
        canvas.pack(side='left', fill='both', expand=True)

        scrollbar = Scrollbar(prof_frame, orient='vertical', command=canvas.yview)
        scrollbar.pack(side='right', fill='y')

        canvas.configure(yscrollcommand=scrollbar.set)

        support_frame = Frame(canvas)
        canvas.create_window((0, 0), window=support_frame, anchor="nw")

        support_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        Label(
            support_frame,
            text=titulo,
            font=("Arial", 14, "bold"),
            fg="#E8FFFF",
            bg="#38A4CB"
        ).pack(pady=(5, 0))

        Label(support_frame, text="Insira o nome:").pack(side='top', anchor='w', pady=(15, 0))
        entry_name = Entry(support_frame, width=30)
        entry_name.pack(side='top', anchor='w')

        Label(support_frame, text="Insira o CPF:").pack(side='top', anchor='w')
        entry_cpf = Entry(support_frame, width=30)
        entry_cpf.pack(side='top', anchor='w')

        Label(support_frame, text="Insira a matrícula:").pack(side='top', anchor='w')
        entry_mat = Entry(support_frame, width=30)
        entry_mat.pack(side='top', anchor='w')

        Label(
            support_frame,
            text="DADOS DE SUA TURMA",
            font=("Arial", 14, "bold"),
            fg="#FFFFFF",
            bg="#ADAA03"
        ).pack(side='top', pady=(50, 10), anchor='w')

        Label(support_frame, text="Digite o ID da turma:").pack(side='top', anchor='w')
        entry_id = Entry(support_frame, width=30)
        entry_id.pack(side='top', anchor='w')

        Label(support_frame, text="Digite o código da disciplina:").pack(side='top', anchor='w')
        entry_cod = Entry(support_frame, width=30)
        entry_cod.pack(side='top', anchor='w')

        Button(
            support_frame,
            width=20,
            height=3,
            text="Confirmar",
            command=callback_confirmar
        ).pack(pady=15)

        return entry_name, entry_cpf, entry_mat, entry_id, entry_cod

    def add_window(self):
        self.addPopup = Toplevel(self.window)
        self.addPopup.title("Adicionar Professor")
        self.addPopup.grab_set()
        (
            self.insert_name,
            self.insert_cpf,
            self.insert_Mat,
            self.insert_ID,
            self.insert_COD
        ) = self._montar_formulario(self.addPopup, "CADASTRO DO PROFESSOR", self.confirm_add)

    def edit_window(self):
        mat_selecionada = self.prof_selecionado.get()
        if not mat_selecionada:
            self.show_popup("Selecione um professor na lista para editar.")
            return

        registro = next((t for t in self.datasList if str(t[2]) == mat_selecionada), None)
        if not registro:
            self.show_popup("Registro não encontrado. Atualize a lista e tente novamente.")
            return

        nome_atual, cpf_atual, mat_atual, id_turma_atual, cod_atual = registro

        self.editPopup = Toplevel(self.window)
        self.editPopup.title("Editar Professor")
        self.editPopup.grab_set()
        (
            self.edit_name,
            self.edit_cpf,
            self.edit_mat,
            self.edit_id,
            self.edit_cod
        ) = self._montar_formulario(
            self.editPopup,
            "EDITAR DADOS DO PROFESSOR",
            lambda: self.confirm_edit(str(cpf_atual), str(mat_atual), int(id_turma_atual))
        )

        self.edit_name.insert(0, str(nome_atual))
        self.edit_cpf.insert(0, str(cpf_atual))
        self.edit_mat.insert(0, str(mat_atual))
        self.edit_id.insert(0, str(id_turma_atual))
        self.edit_cod.insert(0, str(cod_atual))

    def show_professor(self, tupla):
        texto = f"{tupla[0]}  |  Mat: {tupla[2]}  |  Turma: {tupla[3]} ({tupla[4]})"
        rb = Radiobutton(
            self.supportOptions,
            text=texto,
            variable=self.prof_selecionado,
            value=str(tupla[2])
        )
        rb.pack(anchor='w', side='top', pady=2)

    def refresh(self, dados=None):
        """Lista os professores do banco de dados na tela"""
        self.apagar_tudo()
        self.prof_selecionado.set("")

        if dados is None:
            self.searchBar.delete(0, END)
            self.filtro_ativo = False
            self.datasList = self.sql_logic.refresh_logic()
        else:
            self.datasList = dados

        for tupla in self.datasList:
            self.show_professor(tupla)

    def show_popup(self, mensagem):
        popup = Toplevel(self.window)
        popup.geometry("420x220")
        popup.grab_set()
        Label(popup, text=mensagem, wraplength=370, justify="left").pack(expand=True, pady=20, padx=20)

    def _validar_campos(self, name, cpf, mat_str, id_str, cod):
        if not all([name, cpf, mat_str, id_str, cod]):
            self.show_popup("Preencha todos os campos antes de continuar.")
            return None

        if not cpf.isdigit():
            self.show_popup("O CPF deve conter apenas números.")
            return None

        try:
            matricula = int(mat_str)
            id_turma = int(id_str)
        except ValueError:
            self.show_popup("Matrícula e ID da turma devem conter apenas números.")
            return None

        if cod not in self.COD_LIST:
            self.show_popup("Código de disciplina inválido.")
            return None

        return name, cpf, str(matricula), id_turma, cod

    def confirm_add(self):
        validado = self._validar_campos(
            self.insert_name.get().strip(),
            self.insert_cpf.get().strip(),
            self.insert_Mat.get().strip(),
            self.insert_ID.get().strip(),
            self.insert_COD.get().strip().upper()
        )
        if not validado:
            return

        self.name, self.cpf, self.matricula, self.id, self.cod = validado

        if self.id in self.sql_logic.lista_info(1):
            self.show_popup("ID de turma já cadastrado.")
            return

        if self.cpf in self.sql_logic.lista_info(2):
            self.show_popup("CPF já cadastrado.")
            return

        if self.matricula in self.sql_logic.lista_info(3):
            self.show_popup("Matrícula já cadastrada.")
            return

        try:
            self.sql_logic.add_to_bd(
                name=self.name,
                cpf=self.cpf,
                mat=self.matricula,
                id_turma=self.id,
                cod=self.cod
            )
            self.addPopup.destroy()
            self.refresh()
            self.show_popup("Professor cadastrado com sucesso ;)")
        except Exception as erro:
            self.show_popup(f"Erro ao salvar no banco:\n{erro}")

    def confirm_edit(self, cpf_antigo, mat_antiga, id_turma_antigo):
        validado = self._validar_campos(
            self.edit_name.get().strip(),
            self.edit_cpf.get().strip(),
            self.edit_mat.get().strip(),
            self.edit_id.get().strip(),
            self.edit_cod.get().strip().upper()
        )
        if not validado:
            return

        name, cpf_novo, mat_nova, id_turma_novo, cod_novo = validado

        if id_turma_novo != id_turma_antigo and id_turma_novo in self.sql_logic.lista_info(1):
            self.show_popup("ID de turma já cadastrado.")
            return

        if cpf_novo != cpf_antigo and cpf_novo in self.sql_logic.lista_info(2):
            self.show_popup("CPF já cadastrado.")
            return

        if mat_nova != mat_antiga and mat_nova in self.sql_logic.lista_info(3):
            self.show_popup("Matrícula já cadastrada.")
            return

        try:
            self.sql_logic.update_data(
                cpf_antigo=cpf_antigo,
                mat_antiga=mat_antiga,
                id_turma_antigo=id_turma_antigo,
                name=name,
                cpf_novo=cpf_novo,
                mat_nova=mat_nova,
                id_turma_novo=id_turma_novo,
                cod_novo=cod_novo
            )
            self.editPopup.destroy()
            self.refresh()
            self.show_popup("Dados atualizados com sucesso!")
        except Exception as erro:
            self.show_popup(f"Erro ao atualizar no banco:\n{erro}")

    def remove_professor(self):
        mat_selecionada = self.prof_selecionado.get()
        if not mat_selecionada:
            self.show_popup("Selecione um professor na lista para remover.")
            return

        try:
            self.sql_logic.delete_data(mat_selecionada)
            self.refresh()
            self.show_popup("Professor removido com sucesso!")
        except Exception as erro:
            self.show_popup(f"Erro ao remover do banco:\n{erro}")

    def consultar_professor(self):
        mat_selecionada = self.prof_selecionado.get()

        if mat_selecionada:
            registro = next((t for t in self.datasList if str(t[2]) == mat_selecionada), None)
            if registro:
                detalhes = (
                    f"Nome: {registro[0]}\n"
                    f"CPF: {registro[1]}\n"
                    f"Matrícula: {registro[2]}\n"
                    f"ID da Turma: {registro[3]}\n"
                    f"Código da Disciplina: {registro[4]}"
                )
                self.show_popup(detalhes)
            return

        self.buscar_por_texto()

    def apagar_tudo(self):
        for widget in self.supportOptions.winfo_children():
            widget.destroy()


class NoSQLinterface:
    ''' Classe para a interface de interação com o banco não-relacional '''

    FORMACOES = ["Graduação", "Especialização", "Mestrado", "Doutorado"]
    JORNADAS = ["20h", "40h", "DE"]
    STATUS_VINCULO = ["Ativo", "Formando", "Graduado", "Cancelada"]

    def __init__(self):
        self.window = Toplevel(bg="#272727")
        self.window.geometry('1128x896')
        self.window.title("NoSQL - PROFESSORES, ALUNOS E PROJETOS")
        self.nosql_logic = logic.NoSQL()
        self.window.protocol("WM_DELETE_WINDOW", self.fechar_janela)
        self.window.bind("<Button-1>", self._desfocar_busca, add="+")

        ### Imagens ###
        self.addIMG = Image.open(BASE_DIR / "images" / "plus.png")
        self.addIMG = ImageTk.PhotoImage(self.addIMG.resize((30, 30)))
        self.delIMG = Image.open(BASE_DIR / "images" / "delete.png")
        self.delIMG = ImageTk.PhotoImage(self.delIMG.resize((30, 30)))
        self.editIMG = Image.open(BASE_DIR / "images" / "edit.png")
        self.editIMG = ImageTk.PhotoImage(self.editIMG.resize((30, 30)))
        self.consultIMG = Image.open(BASE_DIR / "images" / "file.png")
        self.consultIMG = ImageTk.PhotoImage(self.consultIMG.resize((30, 30)))

        self.window.columnconfigure(0, weight=1)
        self.window.columnconfigure(4, weight=1)
        self.window.rowconfigure(3, weight=1)

        #### TODOS OS FRAMES ####
        self.invisibleFrame1 = Frame(self.window)
        self.invisibleFrame2 = Frame(self.window)

        self.optionsBar = Frame(
            self.window,
            width=200,
            height=680,
            relief='ridge',
            borderwidth=3
        )

        self.infoDisplay = Frame(
            self.window,
            width=700,
            height=680,
            relief='solid',
            borderwidth=3
        )

        self.ctrlFrame = Frame(
            self.window,
            width=165,
            height=680,
            relief='ridge',
            borderwidth=3
        )

        self.invisibleFrame1.grid(column=0, row=3)
        self.invisibleFrame2.grid(column=4, row=3)
        self.optionsBar.grid(column=1, row=3)
        self.infoDisplay.grid(column=2, row=3)
        self.ctrlFrame.grid(column=3, row=3)
        self.optionsBar.pack_propagate(False)
        self.infoDisplay.pack_propagate(False)
        self.ctrlFrame.pack_propagate(False)

        ### OptionsBar - Buttons ###
        self.btADD = Button(self.optionsBar, text=" ADICIONAR", height=40, command=self.add_window, image=self.addIMG, compound='left')
        self.btREMOVE = Button(self.optionsBar, text=" REMOVER", height=40, command=self.remove_registro, image=self.delIMG, compound='left')
        self.btEDITAR = Button(self.optionsBar, text=" EDITAR", height=40, command=self.edit_window, image=self.editIMG, compound='left')
        self.btCONSULTAR = Button(self.optionsBar, text=" CONSULTAR", height=40, command=self.consultar_registro, image=self.consultIMG, compound='left')

        self.btADD.pack(side='top', fill='x', pady=(80, 195))
        self.btREMOVE.pack(side='top', fill='x')
        self.btEDITAR.pack(side='top', fill='x', pady=25)
        self.btCONSULTAR.pack(side='top', fill='x')

        ### ctrlFrame - Filtros ###
        Label(
            self.ctrlFrame,
            text="FILTRAR POR",
            font=("Arial", 10, "bold")
        ).pack(side='top', pady=(80, 20))

        self.btFiltroTodos = Button(
            self.ctrlFrame,
            text="TODOS",
            height=2,
            command=lambda: self.aplicar_filtro("todos")
        )
        self.btFiltroProf = Button(
            self.ctrlFrame,
            text="PROFESSORES",
            height=2,
            command=lambda: self.aplicar_filtro("professores")
        )
        self.btFiltroAlunos = Button(
            self.ctrlFrame,
            text="ALUNOS",
            height=2,
            command=lambda: self.aplicar_filtro("alunos")
        )
        self.btFiltroProjetos = Button(
            self.ctrlFrame,
            text="PROJETOS",
            height=2,
            command=lambda: self.aplicar_filtro("projetos")
        )

        self.btFiltroTodos.pack(side='top', fill='x', padx=10, pady=(0, 15))
        self.btFiltroProf.pack(side='top', fill='x', padx=10, pady=(0, 15))
        self.btFiltroAlunos.pack(side='top', fill='x', padx=10, pady=(0, 15))
        self.btFiltroProjetos.pack(side='top', fill='x', padx=10)

        self.botoes_filtro = {
            "todos": self.btFiltroTodos,
            "professores": self.btFiltroProf,
            "alunos": self.btFiltroAlunos,
            "projetos": self.btFiltroProjetos,
        }
        self.filtro_atual = "todos"
        self._atualizar_estilo_filtros()

        ### infoDisplay - Details ###
        search_frame = Frame(self.infoDisplay)
        search_frame.pack(side='top', anchor='w', pady=(100, 0), padx=(73, 0))

        self.searchBar = Entry(search_frame, width=30)
        self.searchBar.pack(side='left')
        self.searchBar.bind('<Return>', lambda e: self.buscar_por_texto())
        self.searchBar.bind('<KeyRelease>', self.ao_digitar_busca)

        self.btLimparBusca = Button(search_frame, text="✕", width=2, command=self.limpar_busca)
        self.btLimparBusca.pack(side='left', padx=(4, 0))

        self.OptionsDisplay = Frame(
            self.infoDisplay,
            width=550,
            height=450,
            relief='sunken',
            borderwidth=4
        )
        self.OptionsDisplay.pack(side='top')
        self.OptionsDisplay.pack_propagate(False)

        #### Scrollbar para o OptionsDisplay ####
        canvas_opt = Canvas(self.OptionsDisplay)
        canvas_opt.pack(side='left', fill='both', expand=True)

        scrollbar_opt = Scrollbar(self.OptionsDisplay, orient='vertical', command=canvas_opt.yview)
        scrollbar_opt.pack(side='right', fill='y')

        canvas_opt.configure(yscrollcommand=scrollbar_opt.set)

        self.supportOptions = Frame(canvas_opt)
        canvas_opt.create_window((0, 0), window=self.supportOptions, anchor="nw")

        self.supportOptions.bind(
            '<Configure>',
            lambda e: canvas_opt.configure(scrollregion=canvas_opt.bbox("all"))
        )

        self.item_selecionado = StringVar(value="")
        self.datasList = []
        self.refresh()

    def _atualizar_estilo_filtros(self):
        for chave, botao in self.botoes_filtro.items():
            if chave == self.filtro_atual:
                botao.configure(relief='sunken', bg="#D0D0D0")
            else:
                botao.configure(relief='raised', bg="#F0F0F0")

    def aplicar_filtro(self, categoria):
        self.filtro_atual = categoria
        self._atualizar_estilo_filtros()
        self.refresh()

    def fechar_janela(self):
        self.nosql_logic.fechar_conexao()
        self.window.destroy()

    def _desfocar_busca(self, event):
        if not isinstance(event.widget, Entry):
            self.window.focus_set()

    def ao_digitar_busca(self, event):
        if not self.searchBar.get().strip():
            self.refresh()

    def limpar_busca(self):
        self.searchBar.delete(0, END)
        self.window.focus_set()
        self.refresh()

    def buscar_por_texto(self):
        self.refresh(exibir_aviso_vazio=True)

    def refresh(self, exibir_aviso_vazio=False):
        self.apagar_tudo()
        self.item_selecionado.set("")
        termo = self.searchBar.get().strip()

        try:
            self.datasList = self.nosql_logic.listar_registros(
                filtro=self.filtro_atual,
                termo=termo
            )
            for item in self.datasList:
                valor = f"{item['tipo']}:{item['id']}"
                rb = Radiobutton(
                    self.supportOptions,
                    text=item["label"],
                    variable=self.item_selecionado,
                    value=valor
                )
                rb.pack(anchor='w', side='top', pady=2)

            if exibir_aviso_vazio and not self.datasList:
                self.show_popup("Nenhum registro encontrado para essa busca.")
        except Exception as erro:
            self.show_popup(f"Erro ao carregar dados do MongoDB:\n{erro}")

    def _abrir_popup_abas(self, titulo_janela, modo, aba_inicial="professor", doc_id=None, dados_iniciais=None):
        popup = Toplevel(self.window, bg="#272727")
        popup.title(titulo_janela)
        popup.geometry("960x660")
        popup.grab_set()

        popup.columnconfigure(1, weight=1)
        popup.rowconfigure(1, weight=1)

        tab_bar = Frame(popup, width=640, height=45, bg="#1A1A1A")
        tab_bar.pack_propagate(False)
        tab_bar.grid(column=1, row=0, pady=(15, 0))

        container_frame = Frame(popup, width=640, height=580, relief='solid', borderwidth=3)
        container_frame.pack_propagate(False)
        container_frame.grid(column=1, row=1, sticky="ns", pady=(0, 15))

        canvas = Canvas(container_frame)
        canvas.pack(side='left', fill='both', expand=True)

        scrollbar = Scrollbar(container_frame, orient='vertical', command=canvas.yview)
        scrollbar.pack(side='right', fill='y')

        canvas.configure(yscrollcommand=scrollbar.set)

        support_frame = Frame(canvas)
        canvas.create_window((0, 0), window=support_frame, anchor="nw")

        support_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        botoes_aba = {}

        def trocar_aba(tipo):
            for chave, btn in botoes_aba.items():
                if chave == tipo:
                    btn.configure(bg="#38A4CB", fg="#FFFFFF", relief='sunken')
                else:
                    btn.configure(bg="#3A3A3A", fg="#DCDCDC", relief='raised')

            for widget in support_frame.winfo_children():
                widget.destroy()

            canvas.yview_moveto(0)
            pre = dados_iniciais if (modo == "edit" and tipo == aba_inicial) else None

            if tipo == "professor":
                self._render_form_professor(support_frame, popup, modo, doc_id, pre)
            elif tipo == "aluno":
                self._render_form_aluno(support_frame, popup, modo, doc_id, pre)
            elif tipo == "projeto":
                self._render_form_projeto(support_frame, popup, modo, doc_id, pre)

        for chave, texto in [("professor", "PROFESSOR"), ("aluno", "ALUNO"), ("projeto", "PROJETO")]:
            estado = DISABLED if (modo == "edit" and chave != aba_inicial) else NORMAL
            btn = Button(
                tab_bar,
                text=texto,
                font=("Arial", 11, "bold"),
                state=estado,
                command=lambda c=chave: trocar_aba(c)
            )
            btn.pack(side='left', fill='both', expand=True, padx=2)
            botoes_aba[chave] = btn

        trocar_aba(aba_inicial)
        return popup

    def _render_form_professor(self, parent, popup, modo, doc_id=None, pre=None):
        prefixo = "CADASTRO" if modo == "add" else "EDITAR"
        deptos = self.nosql_logic.get_departamentos()
        semestres = self.nosql_logic.get_semestres()

        Label(
            parent,
            text=f"{prefixo} DE PROFESSOR",
            font=("Arial", 14, "bold"),
            fg="#E8FFFF",
            bg="#38A4CB"
        ).pack(pady=(10, 10), padx=20, anchor='w')

        Label(parent, text="Nome completo:").pack(anchor='w', padx=20)
        self.prof_nome = Entry(parent, width=38)
        self.prof_nome.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="CPF:").pack(anchor='w', padx=20)
        self.prof_cpf = Entry(parent, width=38)
        self.prof_cpf.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Matrícula do professor:").pack(anchor='w', padx=20)
        self.prof_mat = Entry(parent, width=38)
        self.prof_mat.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="E-mail:").pack(anchor='w', padx=20)
        self.prof_email = Entry(parent, width=38)
        self.prof_email.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Departamento:").pack(anchor='w', padx=20)
        self.prof_depto = StringVar(value=deptos[0])
        OptionMenu(parent, self.prof_depto, *deptos).pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Formação acadêmica:").pack(anchor='w', padx=20)
        self.prof_formacao = StringVar(value=self.FORMACOES[3])
        OptionMenu(parent, self.prof_formacao, *self.FORMACOES).pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Jornada de trabalho:").pack(anchor='w', padx=20)
        self.prof_jornada = StringVar(value=self.JORNADAS[2])
        OptionMenu(parent, self.prof_jornada, *self.JORNADAS).pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Salário (R$):").pack(anchor='w', padx=20)
        self.prof_salario = Entry(parent, width=20)
        self.prof_salario.pack(anchor='w', padx=20, pady=(0, 6))

        self.prof_chefe = BooleanVar(value=False)
        Checkbutton(
            parent,
            text="Definir como Chefe do Departamento selecionado",
            variable=self.prof_chefe
        ).pack(anchor='w', padx=20, pady=(4, 10))

        Label(
            parent,
            text="TURMA LECIONADA E ALOCAÇÃO",
            font=("Arial", 14, "bold"),
            fg="#FFFFFF",
            bg="#ADAA03"
        ).pack(pady=(15, 10), padx=20, anchor='w')

        Label(parent, text="Código da disciplina (ex: COMP0311, MAT0064):").pack(anchor='w', padx=20)
        self.prof_cod_disc = Entry(parent, width=25)
        self.prof_cod_disc.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Número da turma:").pack(anchor='w', padx=20)
        self.prof_num_turma = Entry(parent, width=15)
        self.prof_num_turma.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Período letivo (Semestre):").pack(anchor='w', padx=20)
        self.prof_semestre = StringVar(value=semestres[0])
        OptionMenu(parent, self.prof_semestre, *semestres).pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Sala (opcional - Alocação):").pack(anchor='w', padx=20)
        self.prof_sala = Entry(parent, width=30)
        self.prof_sala.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Dia e Horário (opcional - Alocação):").pack(anchor='w', padx=20)
        self.prof_horario = Entry(parent, width=30)
        self.prof_horario.pack(anchor='w', padx=20, pady=(0, 10))

        if pre:
            self.prof_nome.insert(0, pre["nome"])
            self.prof_cpf.insert(0, pre["cpf"])
            self.prof_mat.insert(0, pre["mat"])
            self.prof_email.insert(0, pre["email"])
            if pre["depto"] in deptos:
                self.prof_depto.set(pre["depto"])
            if pre["formacao"] in self.FORMACOES:
                self.prof_formacao.set(pre["formacao"])
            if pre["jornada"] in self.JORNADAS:
                self.prof_jornada.set(pre["jornada"])
            self.prof_salario.insert(0, pre["salario"])
            self.prof_chefe.set(pre["chefe"])
            self.prof_cod_disc.insert(0, pre["cod_disc"])
            self.prof_num_turma.insert(0, pre["num_turma"])
            if pre["semestre"] in semestres:
                self.prof_semestre.set(pre["semestre"])
            self.prof_sala.insert(0, pre["sala"])
            self.prof_horario.insert(0, pre["horario"])

        Button(
            parent,
            width=20,
            height=3,
            text="Confirmar",
            command=lambda: self._salvar_professor(popup, modo, doc_id)
        ).pack(pady=15, padx=20, anchor='w')

    def _render_form_aluno(self, parent, popup, modo, doc_id=None, pre=None):
        prefixo = "CADASTRO" if modo == "add" else "EDITAR"
        cursos = self.nosql_logic.get_cursos()

        Label(
            parent,
            text=f"{prefixo} DE ALUNO",
            font=("Arial", 14, "bold"),
            fg="#E8FFFF",
            bg="#38A4CB"
        ).pack(pady=(10, 10), padx=20, anchor='w')

        Label(parent, text="Nome completo:").pack(anchor='w', padx=20)
        self.aluno_nome = Entry(parent, width=38)
        self.aluno_nome.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="CPF:").pack(anchor='w', padx=20)
        self.aluno_cpf = Entry(parent, width=38)
        self.aluno_cpf.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Matrícula do estudante:").pack(anchor='w', padx=20)
        self.aluno_mat = Entry(parent, width=38)
        self.aluno_mat.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Ano de ingresso:").pack(anchor='w', padx=20)
        self.aluno_ano_ingresso = Entry(parent, width=15)
        self.aluno_ano_ingresso.pack(anchor='w', padx=20, pady=(0, 6))

        Label(
            parent,
            text="VÍNCULO ACADÊMICO",
            font=("Arial", 14, "bold"),
            fg="#FFFFFF",
            bg="#2E8B57"
        ).pack(pady=(15, 10), padx=20, anchor='w')

        Label(parent, text="Curso:").pack(anchor='w', padx=20)
        self.aluno_curso = StringVar(value=cursos[0])
        OptionMenu(parent, self.aluno_curso, *cursos).pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Semestre / Período atual (1 a 15):").pack(anchor='w', padx=20)
        self.aluno_periodo = Spinbox(parent, from_=1, to=15, width=8)
        self.aluno_periodo.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Status do vínculo:").pack(anchor='w', padx=20)
        self.aluno_status = StringVar(value=self.STATUS_VINCULO[0])
        OptionMenu(parent, self.aluno_status, *self.STATUS_VINCULO).pack(anchor='w', padx=20, pady=(0, 6))

        Label(
            parent,
            text="DISCIPLINAS / TURMAS MATRICULADAS",
            font=("Arial", 14, "bold"),
            fg="#FFFFFF",
            bg="#ADAA03"
        ).pack(pady=(15, 10), padx=20, anchor='w')

        linha_turma = Frame(parent)
        linha_turma.pack(anchor='w', padx=20, pady=(0, 6))

        Label(linha_turma, text="Código Disciplina:").pack(side='left')
        entry_disc = Entry(linha_turma, width=16)
        entry_disc.pack(side='left', padx=(4, 10))

        Label(linha_turma, text="Nota (opcional):").pack(side='left')
        entry_nota = Entry(linha_turma, width=8)
        entry_nota.pack(side='left', padx=(4, 10))

        self.aluno_turmas_temp = []
        listbox_turmas = Listbox(parent, width=52, height=5)

        def adicionar_disciplina_lista():
            disc = entry_disc.get().strip().upper()
            nota = entry_nota.get().strip()
            if not disc:
                return
            item_texto = f"{disc} | Nota: {nota if nota else 'Em curso'}"
            self.aluno_turmas_temp.append((disc, nota))
            listbox_turmas.insert(END, item_texto)
            entry_disc.delete(0, END)
            entry_nota.delete(0, END)

        def remover_disciplina_lista():
            sel = listbox_turmas.curselection()
            if sel:
                idx = sel[0]
                listbox_turmas.delete(idx)
                self.aluno_turmas_temp.pop(idx)

        Button(linha_turma, text="+ Adicionar", command=adicionar_disciplina_lista).pack(side='left')
        listbox_turmas.pack(anchor='w', padx=20, pady=(0, 4))
        Button(parent, text="Remover disciplina selecionada", command=remover_disciplina_lista).pack(anchor='w', padx=20, pady=(0, 10))

        if pre:
            self.aluno_nome.insert(0, pre["nome"])
            self.aluno_cpf.insert(0, pre["cpf"])
            self.aluno_mat.insert(0, pre["mat"])
            self.aluno_ano_ingresso.insert(0, pre["ano_ingresso"])
            if pre["curso"] in cursos:
                self.aluno_curso.set(pre["curso"])
            self.aluno_periodo.delete(0, END)
            self.aluno_periodo.insert(0, str(pre["periodo"]))
            if pre["status"] in self.STATUS_VINCULO:
                self.aluno_status.set(pre["status"])
            for cod_d, nota_d in pre["turmas"]:
                self.aluno_turmas_temp.append((cod_d, nota_d))
                listbox_turmas.insert(END, f"{cod_d} | Nota: {nota_d if nota_d else 'Em curso'}")

        Button(
            parent,
            width=20,
            height=3,
            text="Confirmar",
            command=lambda: self._salvar_aluno(popup, modo, doc_id)
        ).pack(pady=15, padx=20, anchor='w')

    def _render_form_projeto(self, parent, popup, modo, doc_id=None, pre=None):
        prefixo = "CADASTRO" if modo == "add" else "EDITAR"

        Label(
            parent,
            text=f"{prefixo} DE PLANO E PROJETO",
            font=("Arial", 14, "bold"),
            fg="#E8FFFF",
            bg="#38A4CB"
        ).pack(pady=(10, 10), padx=20, anchor='w')

        Label(parent, text="Matrícula do Professor Orientador:").pack(anchor='w', padx=20)
        self.proj_mat_prof = Entry(parent, width=30)
        self.proj_mat_prof.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Matrícula do Estudante Orientado:").pack(anchor='w', padx=20)
        self.proj_mat_aluno = Entry(parent, width=30)
        self.proj_mat_aluno.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Ano do plano:").pack(anchor='w', padx=20)
        self.proj_ano = Entry(parent, width=15)
        self.proj_ano.pack(anchor='w', padx=20, pady=(0, 6))

        Label(
            parent,
            text="DADOS DO PROJETO",
            font=("Arial", 14, "bold"),
            fg="#FFFFFF",
            bg="#ADAA03"
        ).pack(pady=(15, 10), padx=20, anchor='w')

        Label(parent, text="ID do Projeto:").pack(anchor='w', padx=20)
        self.proj_id = Entry(parent, width=15)
        self.proj_id.pack(anchor='w', padx=20, pady=(0, 6))

        Label(parent, text="Descrição do Projeto:").pack(anchor='w', padx=20)
        self.proj_descricao = Text(parent, width=48, height=4)
        self.proj_descricao.pack(anchor='w', padx=20, pady=(0, 10))

        if pre:
            self.proj_mat_prof.insert(0, pre["mat_prof"])
            self.proj_mat_aluno.insert(0, pre["mat_aluno"])
            self.proj_ano.insert(0, pre["ano"])
            self.proj_id.insert(0, pre["id_projeto"])
            self.proj_descricao.insert("1.0", pre["descricao"])

        Button(
            parent,
            width=20,
            height=3,
            text="Confirmar",
            command=lambda: self._salvar_projeto(popup, modo, doc_id)
        ).pack(pady=15, padx=20, anchor='w')

    # ---------------- AÇÕES DE SALVAMENTO ----------------

    def _salvar_professor(self, popup, modo, doc_id):
        dados = {
            "nome": self.prof_nome.get(),
            "cpf": self.prof_cpf.get(),
            "mat": self.prof_mat.get(),
            "email": self.prof_email.get(),
            "depto": self.prof_depto.get(),
            "formacao": self.prof_formacao.get(),
            "jornada": self.prof_jornada.get(),
            "salario": self.prof_salario.get(),
            "chefe": self.prof_chefe.get(),
            "cod_disc": self.prof_cod_disc.get(),
            "num_turma": self.prof_num_turma.get(),
            "semestre": self.prof_semestre.get(),
            "sala": self.prof_sala.get(),
            "horario": self.prof_horario.get(),
        }
        try:
            if modo == "add":
                self.nosql_logic.add_professor(dados)
                msg = "Professor cadastrado com sucesso!"
            else:
                self.nosql_logic.update_professor(doc_id, dados)
                msg = "Professor atualizado com sucesso!"
            popup.destroy()
            self.refresh()
            self.show_popup(msg)
        except Exception as erro:
            self.show_popup(f"Erro ao salvar professor:\n{erro}")

    def _salvar_aluno(self, popup, modo, doc_id):
        dados = {
            "nome": self.aluno_nome.get(),
            "cpf": self.aluno_cpf.get(),
            "mat": self.aluno_mat.get(),
            "ano_ingresso": self.aluno_ano_ingresso.get(),
            "curso": self.aluno_curso.get(),
            "periodo": self.aluno_periodo.get(),
            "status": self.aluno_status.get(),
            "turmas": list(self.aluno_turmas_temp),
        }
        try:
            if modo == "add":
                self.nosql_logic.add_aluno(dados)
                msg = "Estudante cadastrado com sucesso!"
            else:
                self.nosql_logic.update_aluno(doc_id, dados)
                msg = "Estudante atualizado com sucesso!"
            popup.destroy()
            self.refresh()
            self.show_popup(msg)
        except Exception as erro:
            self.show_popup(f"Erro ao salvar estudante:\n{erro}")

    def _salvar_projeto(self, popup, modo, doc_id):
        dados = {
            "mat_prof": self.proj_mat_prof.get(),
            "mat_aluno": self.proj_mat_aluno.get(),
            "ano": self.proj_ano.get(),
            "id_projeto": self.proj_id.get(),
            "descricao": self.proj_descricao.get("1.0", END).strip(),
        }
        try:
            if modo == "add":
                self.nosql_logic.add_projeto(dados)
                msg = "Plano e projeto cadastrados com sucesso!"
            else:
                self.nosql_logic.update_projeto(doc_id, dados)
                msg = "Plano e projeto atualizados com sucesso!"
            popup.destroy()
            self.refresh()
            self.show_popup(msg)
        except Exception as erro:
            self.show_popup(f"Erro ao salvar projeto:\n{erro}")

    # ---------------- BOTÕES PRINCIPAIS ----------------

    def add_window(self):
        self.addPopup = self._abrir_popup_abas("Adicionar Registro (NoSQL)", "add")

    def edit_window(self):
        selecionado = self.item_selecionado.get()
        if not selecionado:
            self.show_popup("Selecione um registro na lista para editar.")
            return

        tipo, doc_id = selecionado.split(":", 1)
        try:
            if tipo == "professor":
                dados_iniciais = self.nosql_logic.get_professor_para_edicao(doc_id)
            elif tipo == "aluno":
                dados_iniciais = self.nosql_logic.get_aluno_para_edicao(doc_id)
            else:
                dados_iniciais = self.nosql_logic.get_projeto_para_edicao(doc_id)

            self.editPopup = self._abrir_popup_abas(
                "Editar Registro (NoSQL)",
                "edit",
                aba_inicial=tipo,
                doc_id=doc_id,
                dados_iniciais=dados_iniciais
            )
        except Exception as erro:
            self.show_popup(f"Erro ao carregar registro para edição:\n{erro}")

    def remove_registro(self):
        selecionado = self.item_selecionado.get()
        if not selecionado:
            self.show_popup("Selecione um registro na lista para remover.")
            return

        tipo, doc_id = selecionado.split(":", 1)
        try:
            self.nosql_logic.delete_registro(tipo, doc_id)
            self.refresh()
            self.show_popup("Registro removido com sucesso!")
        except Exception as erro:
            self.show_popup(f"Erro ao remover registro:\n{erro}")

    def consultar_registro(self):
        selecionado = self.item_selecionado.get()
        if selecionado:
            tipo, doc_id = selecionado.split(":", 1)
            try:
                detalhes = self.nosql_logic.get_detalhes(tipo, doc_id)
                self.show_popup(detalhes, largura=540, altura=420)
            except Exception as erro:
                self.show_popup(f"Erro ao consultar detalhes:\n{erro}")
            return

        self.buscar_por_texto()

    def show_popup(self, mensagem, largura=440, altura=230):
        popup = Toplevel(self.window)
        popup.geometry(f"{largura}x{altura}")
        popup.grab_set()
        Label(popup, text=mensagem, wraplength=largura - 40, justify="left").pack(expand=True, pady=20, padx=20)

    def apagar_tudo(self):
        for widget in self.supportOptions.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    mainInterface(PostgreInterface, NoSQLinterface)
