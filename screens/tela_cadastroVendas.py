# screens/tela_cadastroCompra.py
import customtkinter as ctk
import sqlite3
import random, string
from datetime import datetime
from typing import List, Dict, Any
from components.botao import Botao

class TelaVendas(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # Conexão com banco
        self.conn = sqlite3.connect("duostore.db")
        self.cursor = self.conn.cursor()
        self.criar_tabelas()

        # Estado
        self.itens_compra: List[Dict[str, Any]] = []
        self.total: float = 0.0
        self.id_compra = self.gerar_id_compra()
        self.selecionado_item: Dict[str, Any] = {}

        # UI
        self.setup_ui()

    # ====================== Setup UI ======================
    def setup_ui(self):
        # Cabeçalho
        self.setup_cabecalho()

        # Scroll principal
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.pack(fill="both", expand=True, pady=(0,10), padx=20)

        # Info compra + busca+carrinho + pagamento + finalizacao
        self.setup_info_compra(parent=self.scroll_frame)
        self.setup_busca_e_carrinho(parent=self.scroll_frame)
        self.setup_pagamento(parent=self.scroll_frame)
        self.setup_finalizacao(parent=self.scroll_frame)

    def setup_cabecalho(self):
        frame_topo = ctk.CTkFrame(self, corner_radius=0)
        frame_topo.pack(fill="x", pady=10, padx=20)
        Botao(frame_topo, "← Voltar", self.voltar_menu, largura=100).pack(side="left", padx=5)
        ctk.CTkLabel(frame_topo, text="Registrar Compra", font=("Arial", 24, "bold")).pack(side="left", padx=20)

    def setup_info_compra(self, parent):
        frame_info = ctk.CTkFrame(parent)
        frame_info.pack(fill="x", pady=10)
        ctk.CTkLabel(frame_info, text="Atendente:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.atendente_entry = ctk.CTkEntry(frame_info, width=200)
        self.atendente_entry.grid(row=0, column=1, padx=5, pady=5)
        ctk.CTkLabel(frame_info, text=f"ID da Compra: {self.id_compra}", font=("Arial", 12, "bold")).grid(row=0, column=2, padx=20, pady=5)

    # ====================== Busca e Carrinho lado a lado ======================
    def setup_busca_e_carrinho(self, parent):
        frame_horizontal = ctk.CTkFrame(parent)
        frame_horizontal.pack(fill="x", pady=10)

        # Bloco busca
        self.frame_busca = ctk.CTkFrame(frame_horizontal)
        self.frame_busca.pack(side="left", fill="both", expand=True, padx=(0,10))

        ctk.CTkLabel(self.frame_busca, text="Buscar item (ID ou Nome):").pack(anchor="w", padx=5, pady=5)
        self.busca_entry = ctk.CTkEntry(self.frame_busca)
        self.busca_entry.pack(fill="x", padx=5, pady=5)
        self.busca_entry.bind("<KeyRelease>", self.atualizar_resultados_busca)

        self.frame_resultados = ctk.CTkScrollableFrame(self.frame_busca, height=200)
        self.frame_resultados.pack(fill="both", padx=5, pady=5, expand=True)

        campos_frame = ctk.CTkFrame(self.frame_busca)
        campos_frame.pack(fill="x", padx=5, pady=5)
        ctk.CTkLabel(campos_frame, text="ID:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.selecionado_id = ctk.CTkEntry(campos_frame, state="readonly")
        self.selecionado_id.grid(row=0, column=1, padx=5, pady=2)

        ctk.CTkLabel(campos_frame, text="Nome:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.selecionado_nome = ctk.CTkEntry(campos_frame, state="readonly")
        self.selecionado_nome.grid(row=0, column=3, padx=5, pady=2)

        ctk.CTkLabel(campos_frame, text="Preço:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.selecionado_preco = ctk.CTkEntry(campos_frame, state="readonly")
        self.selecionado_preco.grid(row=1, column=1, padx=5, pady=2)

        ctk.CTkLabel(campos_frame, text="Quantidade:").grid(row=1, column=2, padx=5, pady=2, sticky="w")
        self.qtd_entry = ctk.CTkEntry(campos_frame)
        self.qtd_entry.grid(row=1, column=3, padx=5, pady=2)

        Botao(self.frame_busca, "Adicionar ao carrinho", self.adicionar_item_selecionado, largura=200).pack(pady=5)

        # Bloco carrinho
        self.frame_carrinho = ctk.CTkFrame(frame_horizontal)
        self.frame_carrinho.pack(side="left", fill="both", expand=True, padx=(10,0))
        ctk.CTkLabel(self.frame_carrinho, text="Carrinho:", font=("Arial", 16, "bold")).pack(anchor="w", padx=5, pady=5)
        self.frame_lista = ctk.CTkScrollableFrame(self.frame_carrinho, width=350, height=300)
        self.frame_lista.pack(fill="both", expand=True, padx=5, pady=5)

    # ====================== Pagamento ======================
    def setup_pagamento(self, parent):
        self.frame_pag = ctk.CTkFrame(parent)
        self.frame_pag.pack(pady=10, fill="x")
        ctk.CTkLabel(self.frame_pag, text="Forma de pagamento:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.forma_var = ctk.StringVar(value="Pix")
        ctk.CTkOptionMenu(self.frame_pag, values=["Pix","Cartão","Dinheiro"], variable=self.forma_var, command=self.atualizar_forma_pag).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        self.frame_pag_dinamico = ctk.CTkFrame(self.frame_pag)
        self.frame_pag_dinamico.grid(row=0, column=2, padx=10, pady=5, sticky="w")
        self.recebido_entry = ctk.CTkEntry(self.frame_pag_dinamico, placeholder_text="Valor recebido (R$)")
        self.label_troco = ctk.CTkLabel(self.frame_pag_dinamico, text="")

    # ====================== Finalização ======================
    def setup_finalizacao(self, parent):
        frame_final = ctk.CTkFrame(parent, fg_color="transparent")
        frame_final.pack(fill="x", pady=10)
        self.label_total = ctk.CTkLabel(frame_final, text="Total: R$ 0.00", font=("Arial", 16, "bold"))
        self.label_total.pack(side="right", padx=(0,20))
        Botao(frame_final, "Finalizar Compra", self.finalizar_compra, largura=200).pack(side="right", padx=(0,20))

    # ====================== Banco de Dados ======================
    def criar_tabelas(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS compras (
                id TEXT PRIMARY KEY,
                atendente TEXT,
                data TEXT,
                total REAL,
                forma_pagamento TEXT,
                recebido REAL,
                troco REAL,
                tipo_cartao TEXT,
                parcelas INTEGER
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS estoque (
                id TEXT PRIMARY KEY,
                nome TEXT NOT NULL,
                valor REAL NOT NULL,
                quantidade INTEGER NOT NULL
            )
        """)
        # Criação da tabela de itens de compra
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS itens_compra (
                id_compra TEXT,
                nome_item TEXT,
                quantidade INTEGER,
                valor_unitario REAL,
                FOREIGN KEY (id_compra) REFERENCES compras(id)
            )
        """)
        self.conn.commit()

    # ====================== Outros Métodos ======================
    def gerar_id_compra(self) -> str:
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

    def voltar_menu(self):
        from screens.tela_menu import TelaMenu
        self.master.mostrar_tela(TelaMenu)

    # ====================== Busca, Seleção e Carrinho ======================
    def atualizar_resultados_busca(self, event=None):
        termo = self.busca_entry.get().strip().upper()
        for widget in self.frame_resultados.winfo_children():
            widget.destroy()
        if not termo: return
        self.cursor.execute("""
            SELECT id, nome, valor, quantidade FROM estoque
            WHERE UPPER(id) LIKE ? OR UPPER(nome) LIKE ?
        """, (f"%{termo}%","%"+termo+"%"))
        resultados = self.cursor.fetchall()
        for res in resultados:
            item_id, nome, valor, qtd_disponivel = res
            Botao(self.frame_resultados, f"{item_id} | {nome} | R${valor:.2f} | Estoque: {qtd_disponivel}",
                lambda i=res: self.selecionar_item(i), largura=600).pack(fill="x", padx=5, pady=2)

    def selecionar_item(self, item):
        item_id, nome, valor, qtd_disponivel = item
        if qtd_disponivel <= 0:
            print("Item sem estoque!")
            return
        self.selecionado_item = {"id": item_id, "nome": nome, "preco": valor, "quantidade_disponivel": qtd_disponivel}
        for entry, value in [(self.selecionado_id,item_id),(self.selecionado_nome,nome),(self.selecionado_preco,f"{valor:.2f}")]:
            entry.configure(state="normal")
            entry.delete(0, ctk.END)
            entry.insert(0, str(value))
            entry.configure(state="readonly")
        self.qtd_entry.delete(0, ctk.END)


    def adicionar_item_selecionado(self):
        if not self.selecionado_item:
            print("Nenhum item selecionado!")
            return
        try:
            qtd = int(self.qtd_entry.get())
            if qtd <= 0:
                raise ValueError("Quantidade deve ser >0")

            # Busca estoque real no banco
            self.cursor.execute("SELECT quantidade FROM estoque WHERE id=?", (self.selecionado_item["id"],))
            result = self.cursor.fetchone()
            if result is None:
                raise ValueError("Item não encontrado no estoque")
            qtd_disponivel_real = result[0]

            # Soma quantidade já no carrinho
            qtd_no_carrinho = sum(i["qtd"] for i in self.itens_compra if i["id"] == self.selecionado_item["id"])
            if qtd + qtd_no_carrinho > qtd_disponivel_real:
                raise ValueError(f"Quantidade maior que estoque disponível ({qtd_disponivel_real - qtd_no_carrinho})")

            # Adiciona item ao carrinho
            self.itens_compra.append({
                "id": self.selecionado_item["id"],
                "nome": self.selecionado_item["nome"].upper(),
                "qtd": qtd,
                "valor": self.selecionado_item["preco"]
            })

            self.atualizar_lista()

            # Limpa seleção
            for entry in [self.selecionado_id, self.selecionado_nome, self.selecionado_preco, self.qtd_entry]:
                entry.configure(state="normal")
                entry.delete(0, "end")
                entry.configure(state="readonly")
            self.selecionado_item = {}
            self.busca_entry.delete(0, "end")
            for w in self.frame_resultados.winfo_children(): w.destroy()

        except ValueError as e:
            print("Erro:", e)


    def atualizar_lista(self):
        for w in self.frame_lista.winfo_children(): w.destroy()
        self.total=0
        for item in self.itens_compra:
            total_item = item["qtd"]*item["valor"]
            self.total += total_item
            ctk.CTkLabel(self.frame_lista, text=f"{item['nome']} | Qtd: {item['qtd']} | Unit: R${item['valor']:.2f} | Total: R${total_item:.2f}", anchor="w").pack(fill="x", padx=5,pady=2)
        self.label_total.configure(text=f"Total: R$ {self.total:.2f}")

    # ====================== Pagamento ======================
    def atualizar_forma_pag(self, forma_pag):
        for w in self.frame_pag_dinamico.winfo_children(): w.pack_forget()
        if forma_pag=="Dinheiro":
            self.recebido_entry.pack(side="left", padx=10,pady=5)
            self.recebido_entry.bind("<KeyRelease>", self.calcular_troco)
            self.label_troco.pack(side="left", padx=10,pady=5)
        elif forma_pag=="Cartão":
            self.setup_cartao_interface()

    def setup_cartao_interface(self):
        self.cartao_tipo_var = ctk.StringVar(value="Crédito")
        self.cartao_tipo_menu = ctk.CTkOptionMenu(self.frame_pag_dinamico, values=["Crédito","Débito"], variable=self.cartao_tipo_var, width=120)
        self.cartao_tipo_menu.pack(side="left", padx=10, pady=5)

    def calcular_troco(self,event=None):
        try:
            recebido = float(self.recebido_entry.get())
            troco = recebido - self.total
            if troco<0: self.label_troco.configure(text=f"Faltam: R$ {abs(troco):.2f}", text_color="red")
            else: self.label_troco.configure(text=f"Troco: R$ {troco:.2f}", text_color="green")
        except ValueError:
            self.label_troco.configure(text="")

    # ====================== Finalização ======================
    def validar_compra(self):
        if not self.atendente_entry.get().strip(): print("Erro: Atendente é obrigatório"); return False
        if not self.itens_compra: print("Erro: Adicione pelo menos um item"); return False
        if self.forma_var.get()=="Dinheiro":
            try:
                recebido=float(self.recebido_entry.get())
                if recebido<self.total: print("Erro: Valor recebido menor que total"); return False
            except ValueError: print("Erro: Valor recebido inválido"); return False
        return True

    def finalizar_compra(self):
        if not self.validar_compra():
            return

        forma_pag = self.forma_var.get()
        recebido, troco = (float(self.recebido_entry.get()), float(self.recebido_entry.get()) - self.total) if forma_pag == "Dinheiro" else (0.0, 0.0)
        tipo_cartao = self.cartao_tipo_var.get() if forma_pag == "Cartão" else None
        parcelas = int(self.parcelas_var.get()) if forma_pag == "Cartão" and tipo_cartao == "Crédito" else None

        # Salva compra
        self.cursor.execute(
            "INSERT INTO compras VALUES (?,?,?,?,?,?,?,?,?)",
            (self.id_compra, self.atendente_entry.get().strip(), datetime.now().strftime("%Y-%m-%d %H:%M"),
            self.total, forma_pag, recebido, troco, tipo_cartao, parcelas)
        )

        # Atualiza estoque e salva itens
        for item in self.itens_compra:
            # Atualiza estoque
            self.cursor.execute(
                "UPDATE estoque SET quantidade = quantidade - ? WHERE id=?",
                (item["qtd"], item["id"])
            )
            # Salva item
            self.cursor.execute(
                "INSERT INTO itens_compra (id_compra, nome_item, quantidade, valor_unitario) VALUES (?,?,?,?)",
                (self.id_compra, item["nome"], item["qtd"], item["valor"])
            )

        self.conn.commit()
        print("Compra registrada com sucesso!")
        self.voltar_menu()

    def __del__(self):
        if hasattr(self,'conn'): self.conn.close()
