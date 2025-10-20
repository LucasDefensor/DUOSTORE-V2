import datetime
import customtkinter as ctk
import sqlite3
from components.botao import Botao
from screens.tela_historico import TelaHistorico


class TelaEstoque(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.produtos = []
        self.produto_selecionado_index = None

        # === Conexão com banco de dados ===
        self.conn = sqlite3.connect("duostore.db")
        self.cursor = self.conn.cursor()
        self.criar_tabela_estoque()
        self.criar_tabela_historico()

        # ===== Frame topo =====
        frame_topo = ctk.CTkFrame(self, corner_radius=0)
        frame_topo.pack(fill="x", pady=10, padx=20)

        Botao(frame_topo, "← Back", self.voltar_menu, pad_x=5, pad_y=5).pack(side="left")
        titulo = ctk.CTkLabel(frame_topo, text="Estoque", font=("Arial", 24, "bold"))
        titulo.pack(side="left", padx=20)

        # ===== Frame de botões =====
        frame_botoes = ctk.CTkFrame(self)
        frame_botoes.pack(pady=10, padx=20, fill="x")

        Botao(frame_botoes, "+", self.mostrar_area_criacao, pad_x=5, pad_y=5).pack(side="left")
        Botao(frame_botoes, "Del", self.deletar_produto, pad_x=5, pad_y=5).pack(side="left")
        Botao(frame_botoes, "Recarregar", self.recarregar, pad_x=5, pad_y=5).pack(side="left")
        Botao(frame_botoes, "Histórico", lambda: self.master.mostrar_tela(TelaHistorico), pad_x=5, pad_y=5).pack(side="left")

        # ===== Frame de criação de produto =====
        self.frame_criacao = ctk.CTkFrame(self)
        self.frame_criacao.pack_forget()

        self.nome_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="Nome")
        self.nome_entry.grid(row=0, column=0, padx=5, pady=5)

        self.tipo_var = ctk.StringVar(value="Camisa")
        ctk.CTkOptionMenu(
            self.frame_criacao,
            values=["Camisa", "Short", "Bone", "Cueca", "Outro"],
            variable=self.tipo_var
        ).grid(row=0, column=1, padx=5, pady=5)

        self.quantidade_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="Quantidade")
        self.quantidade_entry.grid(row=1, column=0, padx=5, pady=5)

        self.valor_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="Valor unitário (R$)")
        self.valor_entry.grid(row=2, column=0, padx=5, pady=5)

        Botao(
            self.frame_criacao,
            "Adicionar Produto",
            self.adicionar_produto,
            largura=200
        ).grid(row=2, column=1, padx=5, pady=5)

        # ===== Frame lista de produtos =====
        self.frame_lista = ctk.CTkScrollableFrame(self, width=760, height=300, corner_radius=10)
        self.frame_lista.pack(pady=20, padx=20, fill="both", expand=True)

        self.carregar_produtos()

    # ==== Banco de dados ====
    def criar_tabela_estoque(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS estoque (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT,
                tipo TEXT,
                quantidade INTEGER,
                valor REAL
            )
        """)
        self.conn.commit()

    def criar_tabela_historico(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS historico_estoque (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_produto INTEGER,
                campo_alterado TEXT,
                valor_antigo TEXT,
                valor_novo TEXT,
                data TEXT
            )
        """)
        self.conn.commit()

    def carregar_produtos(self):
        self.cursor.execute("SELECT * FROM estoque")
        rows = self.cursor.fetchall()

        self.produtos = []
        for row in rows:
            self.produtos.append({
                "id": row[0],
                "nome": row[1],
                "tipo": row[2],
                "quantidade": row[3],
                "valor": row[4],
            })

        self.atualizar_lista()

    # Mostrar/ocultar criação
    def mostrar_area_criacao(self):
        if self.frame_criacao.winfo_ismapped():
            self.frame_criacao.pack_forget()
        else:
            self.frame_criacao.pack(pady=10, padx=20, fill="x")

    # Voltar menu
    def voltar_menu(self):
        from screens.tela_menu import TelaMenu
        self.master.mostrar_tela(TelaMenu)

    # Adicionar produto
    def adicionar_produto(self):
        try:
            nome = self.nome_entry.get().upper()
            tipo = self.tipo_var.get().upper()
            quantidade = int(self.quantidade_entry.get())
            valor = float(self.valor_entry.get())

            # Inserir no estoque
            self.cursor.execute("""
                INSERT INTO estoque (nome, tipo, quantidade, valor)
                VALUES (?, ?, ?, ?)
            """, (nome, tipo, quantidade, valor))
            self.conn.commit()

            # Pegar ID gerado
            id_criado = self.cursor.lastrowid

            # Registrar histórico
            self.cursor.execute("""
                INSERT INTO historico_estoque (id_produto, campo_alterado, valor_antigo, valor_novo, data)
                VALUES (?, ?, ?, ?, ?)
            """, (
                id_criado,
                "CRIACAO",
                "",
                f"Nome:{nome} Tipo:{tipo} Qtd:{quantidade} Valor:{valor}",
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            ))
            self.conn.commit()

            self.limpar_campos()
            self.carregar_produtos()

        except Exception as e:
            print("Erro ao adicionar produto:", e)

    # Editar produto
    def salvar_edicao(self):
        try:
            produto = self.produtos[self.produto_selecionado_index]
            novo_nome = self.nome_entry.get().upper()
            novo_tipo = self.tipo_var.get().upper()
            nova_qtd = int(self.quantidade_entry.get())
            novo_valor = float(self.valor_entry.get())

            campos = ["nome", "tipo", "quantidade", "valor"]
            for campo in campos:
                antigo = produto[campo]
                novo = locals()[f"novo_{campo}"] if campo != "valor" else novo_valor
                if antigo != novo:
                    self.cursor.execute("""
                        INSERT INTO historico_estoque (id_produto, campo_alterado, valor_antigo, valor_novo, data)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        produto["id"], campo, str(antigo), str(novo),
                        datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                    ))
            self.conn.commit()

            self.cursor.execute("""
                UPDATE estoque
                SET nome=?, tipo=?, quantidade=?, valor=?
                WHERE id=?
            """, (novo_nome, novo_tipo, nova_qtd, novo_valor, produto["id"]))
            self.conn.commit()

            self.limpar_campos()
            self.carregar_produtos()
            self.botao_adicionar.configure(text="Adicionar Produto", command=self.adicionar_produto)

        except Exception as e:
            print("Erro ao salvar edição:", e)

    # Limpar campos
    def limpar_campos(self):
        self.nome_entry.delete(0, ctk.END)
        self.quantidade_entry.delete(0, ctk.END)
        self.valor_entry.delete(0, ctk.END)

    # Deletar produto
    def deletar_produto(self):
        if self.produto_selecionado_index is not None:
            produto = self.produtos[self.produto_selecionado_index]

            # Registrar histórico antes de deletar
            self.cursor.execute("""
                INSERT INTO historico_estoque (id_produto, campo_alterado, valor_antigo, valor_novo, data)
                VALUES (?, ?, ?, ?, ?)
            """, (
                produto["id"], "DELETADO",
                f"Nome:{produto['nome']} Tipo:{produto['tipo']} Qtd:{produto['quantidade']} Valor:{produto['valor']}",
                "", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            ))
            self.conn.commit()

            self.cursor.execute("DELETE FROM estoque WHERE id=?", (produto["id"],))
            self.conn.commit()
            self.produto_selecionado_index = None
            self.carregar_produtos()
        else:
            print("Nenhum produto selecionado")

    # Recarregar lista
    def recarregar(self):
        self.carregar_produtos()

    # Atualizar lista
    def atualizar_lista(self):
        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        for index, produto in enumerate(self.produtos):
            texto = (
                f"ID: {produto['id']} | Nome: {produto['nome']} | Tipo: {produto['tipo']} | "
                f"Qtd: {produto['quantidade']} | Valor: R${produto['valor']}"
            )
            label = ctk.CTkLabel(self.frame_lista, text=texto, font=("Arial", 14), anchor="w")
            label.pack(pady=3, padx=5, fill="x")
            label.bind("<Button-1>", lambda e, i=index: self.selecionar_produto(i))

    # Selecionar produto
    def selecionar_produto(self, index):
        self.produto_selecionado_index = index
        for i, widget in enumerate(self.frame_lista.winfo_children()):
            if i == index:
                widget.configure(fg_color="#87CEFA")  # azul claro
            else:
                widget.configure(fg_color=self.cget("fg_color") or "transparent")