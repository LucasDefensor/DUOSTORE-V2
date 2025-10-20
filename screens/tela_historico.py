import datetime
import customtkinter as ctk
import sqlite3
from components.botao import Botao

class TelaHistorico(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # === Conexão com banco ===
        self.conn = sqlite3.connect("duostore.db")
        self.cursor = self.conn.cursor()

        # === Cabeçalho ===
        frame_topo = ctk.CTkFrame(self, corner_radius=0)
        frame_topo.pack(fill="x", pady=10, padx=20)

        Botao(frame_topo, "← Voltar", self.voltar_menu, largura=100).pack(side="left", padx=5)
        titulo = ctk.CTkLabel(frame_topo, text="Histórico", font=("Arial", 24, "bold"))
        titulo.pack(side="left", padx=20)

        # === Tabview para separar histórico ===
        self.tabs = ctk.CTkTabview(self, width=800, height=400)
        self.tabs.pack(pady=10, padx=20, fill="both", expand=True)

        self.tabs.add("Vendas")
        self.tabs.add("Estoque")

        # Frames internos
        self.frame_vendas = self.tabs.tab("Vendas")
        self.frame_estoque = self.tabs.tab("Estoque")

        # Scrollable para cada aba
        self.scroll_vendas = ctk.CTkScrollableFrame(self.frame_vendas, width=780, height=380)
        self.scroll_vendas.pack(fill="both", expand=True, padx=5, pady=5)

        self.scroll_estoque = ctk.CTkScrollableFrame(self.frame_estoque, width=780, height=380)
        self.scroll_estoque.pack(fill="both", expand=True, padx=5, pady=5)

        # Carregar históricos
        self.carregar_historico_vendas()
        self.carregar_historico_estoque()

    # ==== Voltar para menu ====
    def voltar_menu(self):
        from screens.tela_menu import TelaMenu
        self.master.mostrar_tela(TelaMenu)

    # ==== Histórico de vendas ====
    def carregar_historico_vendas(self):
        for w in self.scroll_vendas.winfo_children():
            w.destroy()

        try:
            self.cursor.execute("SELECT * FROM compras ORDER BY data DESC")
            compras = self.cursor.fetchall()

            if not compras:
                ctk.CTkLabel(self.scroll_vendas, text="Nenhuma venda registrada.", font=("Arial", 14)).pack(pady=20)
                return

            for compra in compras:
                if len(compra) == 7:
                    id_compra, atendente, data, total, forma_pag, recebido, troco = compra
                    tipo_cartao = None
                    parcelas = None
                else:
                    id_compra, atendente, data, total, forma_pag, recebido, troco, tipo_cartao, parcelas = compra

                data_format = datetime.datetime.strptime(data, "%Y-%m-%d %H:%M").strftime("%d/%m/%Y %H:%M")
                texto_compra = f"ID: {id_compra} | Atendente: {atendente} | Data: {data_format} | Total: R${total:.2f} | Pagamento: {forma_pag}"
                if forma_pag == "Dinheiro":
                    texto_compra += f" | Recebido: R${recebido:.2f} | Troco: R${troco:.2f}"
                elif forma_pag == "Cartão":
                    texto_compra += f" | Tipo: {tipo_cartao or '-'}"
                    if tipo_cartao == "Crédito" and parcelas and parcelas > 1:
                        texto_compra += f" | Parcelas: {parcelas}x"

                frame_compra = ctk.CTkFrame(self.scroll_vendas, fg_color="#000000", corner_radius=5)
                frame_compra.pack(fill="x", pady=5, padx=5)
                ctk.CTkLabel(frame_compra, text=texto_compra, font=("Arial", 12, "bold"), anchor="w").pack(fill="x", padx=5, pady=2)

                frame_itens = ctk.CTkFrame(frame_compra, fg_color="#000000", corner_radius=5)
                frame_itens.pack(fill="x", padx=10, pady=5)

                self.cursor.execute("SELECT nome_item, quantidade, valor_unitario FROM itens_compra WHERE id_compra=?", (id_compra,))
                itens = self.cursor.fetchall()
                for nome_item, qtd, valor in itens:
                    ctk.CTkLabel(frame_itens, text=f"{nome_item} | Qtd: {qtd} | Unit: R${valor:.2f}", anchor="w").pack(fill="x", padx=5, pady=1)

                ctk.CTkFrame(self.scroll_vendas, height=2, fg_color="#000000").pack(fill="x", padx=5, pady=5)

        except Exception as e:
            ctk.CTkLabel(self.scroll_vendas, text=f"Erro ao carregar histórico: {e}", text_color="red").pack(pady=20)

    # ==== Histórico do estoque ====
    def carregar_historico_estoque(self):
        for w in self.scroll_estoque.winfo_children():
            w.destroy()

        try:
            self.cursor.execute("SELECT * FROM historico_estoque ORDER BY data DESC")
            rows = self.cursor.fetchall()

            if not rows:
                ctk.CTkLabel(self.scroll_estoque, text="Nenhuma alteração no estoque.", font=("Arial", 14)).pack(pady=20)
                return

            for row in rows:
                texto = f"ID Produto: {row[1]} | Campo: {row[2]} | De: {row[3]} | Para: {row[4]} | Data: {row[5]}"
                ctk.CTkLabel(self.scroll_estoque, text=texto, font=("Arial", 12), anchor="w").pack(fill="x", padx=5, pady=2)

                ctk.CTkFrame(self.scroll_estoque, height=1, fg_color="#000000").pack(fill="x", padx=5, pady=2)

        except Exception as e:
            ctk.CTkLabel(self.scroll_estoque, text=f"Erro ao carregar histórico do estoque: {e}", text_color="red").pack(pady=20)
