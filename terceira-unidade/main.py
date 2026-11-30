from tkinter import *
from PIL import ImageTk, Image
import logic as sql
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent


class mainInterface:
    ''' Classe da tela inicial '''

    def __init__(self, interSQL, interNOSQL):

        self.root = Tk()
        self.root.title("UNIVERSIDADATA - Dados acadêmicos")
        self.root.geometry("1280x720")
        self.root.configure(bg='#1A1A1A')
        
        # Imagem da logo
        self.logo = Image.open(BASE_DIR / "images" / "Image.png")
        self.logo = ImageTk.PhotoImage(self.logo.resize((300, 65)))

        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)

        # -- Frames de margem --
        self.topFrame = Frame(self.root, width=300, height=120)
        self.topFrame.configure(bg='#1A1A1A')
        self.topFrame.grid(column=1, row=0)

        self.mainFrame = Frame(self.root, width=900, height=680)
        self.mainFrame.grid(column=1, row=1)
        self.mainFrame.pack_propagate(False)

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
        self.sql_logic = sql.SQL()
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

    def __init__(self):
        self.window = Toplevel()
        self.window.geometry('1128x896')
        self.window.title("NoSQL - PROFESSORES E ALUNOS")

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
        self.btADD = Button(self.optionsBar, text="ADICIONAR", height=3)
        self.btREMOVE = Button(self.optionsBar, text="REMOVER", height=3)
        self.btEDITAR = Button(self.optionsBar, text="EDITAR", height=3)

        self.btADD.pack(side='top', fill='x', pady=(250, 25))
        self.btREMOVE.pack(side='top', fill='x', pady=(0, 25))
        self.btEDITAR.pack(side='top', fill='x')

        ### infoDisplay - Details ###
        self.searchBar = Entry(self.infoDisplay, width=30)
        self.OptionsDisplay = Frame(
            self.infoDisplay,
            width=550,
            height=450,
            relief='sunken',
            borderwidth=4
        )

        self.searchBar.pack(side='top', anchor='w', pady=(100, 0), padx=(73, 0))
        self.OptionsDisplay.pack(side='top')
        self.OptionsDisplay.pack_propagate(False)

        #### Scrollbar para o OptionsDisplay ####
        self.canvas = Canvas(self.OptionsDisplay)
        self.canvas.pack(side='left', fill='both', expand=1)

        self.scrollbar = Scrollbar(self.OptionsDisplay, orient='vertical', command=self.canvas.yview)
        self.scrollbar.pack(side='right', fill='y', expand=1, padx=(150, 0))

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.supportFrame = Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.supportFrame, anchor="nw")

        for thing in range(100):
            Button(self.supportFrame, text=f"Number {thing}").pack()


telaMain = mainInterface(PostgreInterface, NoSQLinterface)