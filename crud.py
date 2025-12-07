import os
import sqlite3
from cryptography.fernet import Fernet
import tkinter as tk
from tkinter import messagebox, Listbox, END

ARQUIVO_CHAVE = "chave.key"
ARQUIVO_BD = "senhas.db"

def gerar_chave():
    chave = Fernet.generate_key()
    with open(ARQUIVO_CHAVE, "wb") as f:
        f.write(chave)
    return chave

def carregar_chave():
    if os.path.exists(ARQUIVO_CHAVE):
        with open(ARQUIVO_CHAVE, "rb") as f:
            return f.read()
    return gerar_chave()

CHAVE = carregar_chave()
CRIPTOGRAFADOR = Fernet(CHAVE)

def criptografar_senha(senha):
    return CRIPTOGRAFADOR.encrypt(senha.encode()).decode()

def descriptografar_senha(senha_cript):
    return CRIPTOGRAFADOR.decrypt(senha_cript.encode()).decode()

# banco de dados SQLite

def init_db():
    conn = sqlite3.connect(ARQUIVO_BD)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS senhas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site TEXT NOT NULL,
            usuario TEXT NOT NULL,
            senha TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def db_list_all():
    conn = sqlite3.connect(ARQUIVO_BD)
    cur = conn.cursor()
    cur.execute("SELECT id, site, usuario, senha FROM senhas ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "site": r[1], "usuario": r[2], "senha": r[3]} for r in rows]

def db_overwrite_all(dados):
    conn = sqlite3.connect(ARQUIVO_BD)
    cur = conn.cursor()
    cur.execute("DELETE FROM senhas")
    for d in dados:
        cur.execute("INSERT INTO senhas (site, usuario, senha) VALUES (?, ?, ?)",
                    (d["site"], d["usuario"], d["senha"]))
    conn.commit()
    conn.close()

def db_delete_by_id(rowid):
    conn = sqlite3.connect(ARQUIVO_BD)
    cur = conn.cursor()
    cur.execute("DELETE FROM senhas WHERE id = ?", (rowid,))
    conn.commit()
    conn.close()

init_db()

def carregar_dados():
    return db_list_all()

def salvar_dados(dados):
    db_overwrite_all(dados)

class GerenciadorDeSenhas:
    def __init__(self):
        self.dados = carregar_dados()
        self.site = ""
        self.usuario = ""
        self.senha = ""
        self.indice_selecionado = -1

    def adicionar_entrada(self):
        if self.site != "" and self.usuario != "" and self.senha != "":
            senha_segura = criptografar_senha(self.senha)
            entrada = {"site": self.site, "usuario": self.usuario, "senha": senha_segura}
            self.dados.append(entrada)
            salvar_dados(self.dados)
            self.dados = carregar_dados()
            self.limpar_campos()
            return "Senha salva com sucesso!"
        return "Preencha todos os campos!"

    def listar_entradas(self):
        self.dados = carregar_dados()
        lista = []
        for i, e in enumerate(self.dados):
            lista.append(f"{i} - {e['site']} | {e['usuario']}")
        return lista

    def selecionar_entrada(self, indice):
        if 0 <= indice < len(self.dados):
            self.indice_selecionado = indice
            self.site = self.dados[indice]["site"]
            self.usuario = self.dados[indice]["usuario"]
            return "Entrada selecionada"
        return "Índice inválido"

    def mostrar_senha(self):
        if self.indice_selecionado == -1:
            return "Nenhuma entrada selecionada"
        senha_cript = self.dados[self.indice_selecionado]["senha"]
        return descriptografar_senha(senha_cript)

    def excluir_entrada(self):
        if self.indice_selecionado == -1:
            return "Nenhuma entrada selecionada"
        rowid = self.dados[self.indice_selecionado]["id"]
        db_delete_by_id(rowid)
        self.dados.pop(self.indice_selecionado)
        salvar_dados(self.dados)
        self.dados = carregar_dados()
        self.indice_selecionado = -1
        return "Entrada excluída!"

    def limpar_campos(self):
        self.site = ""
        self.usuario = ""
        self.senha = ""
        self.indice_selecionado = -1

# Tkinter

class Interface:
    def __init__(self, ger):
        self.ger = ger
        self.mostrar_senha_login = False
        self.mostrar_senha_main = False
        self.build_login_window()

    # janela 1 – login/cadastro
    def build_login_window(self):
        self.login_win = tk.Tk()
        self.login_win.title("Crud")
        self.login_win.geometry("350x460")
        self.login_win.config(bg="#1c1c1e")
        self.login_win.resizable(False, False)

        tk.Label(self.login_win, text="Cadastro",
                 font=("Billabong", 40), fg="white",
                 bg="#1c1c1e").pack(pady=15)

        tk.Label(self.login_win, text="E-mail:",
                 fg="white", bg="#1c1c1e").pack(anchor="w", padx=25)
        self.entry_site = tk.Entry(self.login_win, font=("Arial", 12),
                                   bg="#2c2c2e", fg="white", bd=0, width=30)
        self.entry_site.pack(pady=6)

        tk.Label(self.login_win, text="Usuário:",
                 fg="white", bg="#1c1c1e").pack(anchor="w", padx=25)
        self.entry_usuario = tk.Entry(self.login_win, font=("Arial", 12),
                                      bg="#2c2c2e", fg="white", bd=0, width=30)
        self.entry_usuario.pack(pady=6)

        tk.Label(self.login_win, text="Senha:",
                 fg="white", bg="#1c1c1e").pack(anchor="w", padx=25)

        senha_frame = tk.Frame(self.login_win, bg="#1c1c1e")
        senha_frame.pack()

        self.entry_senha = tk.Entry(senha_frame, font=("Arial", 12),
                                    bg="#2c2c2e", fg="white",
                                    bd=0, width=20, show="•")
        self.entry_senha.grid(row=0, column=0, padx=6, pady=8)

        self.btn_toggle_login = tk.Button(
            senha_frame, text="Mostrar", width=8,
            bg="#3a3a3c", fg="white", bd=0,
            command=self.toggle_senha_login
        )
        self.btn_toggle_login.grid(row=0, column=1)

        tk.Button(self.login_win, text="Entrar",
                  font=("Arial", 13, "bold"),
                  bg="#4c59e8", fg="white",
                  width=28, bd=0,
                  command=self.acao_entrar).pack(pady=15)

        tk.Button(self.login_win, text="Abrir Gerenciador",
                  bg="#2f2f31", fg="white",
                  width=18, bd=0,
                  command=self.open_main_window).pack()

        self.login_win.mainloop()

    def toggle_senha_login(self):
        self.mostrar_senha_login = not self.mostrar_senha_login
        if self.mostrar_senha_login:
            self.entry_senha.config(show="")
            self.btn_toggle_login.config(text="Ocultar")
        else:
            self.entry_senha.config(show="•")
            self.btn_toggle_login.config(text="Mostrar")

    def acao_entrar(self):
        self.ger.site = self.entry_site.get()
        self.ger.usuario = self.entry_usuario.get()
        self.ger.senha = self.entry_senha.get()

        msg = self.ger.adicionar_entrada()
        messagebox.showinfo("Status", msg)
        self.open_main_window()

    # janela 2 – gerenciador
    def open_main_window(self):
        if hasattr(self, "main_win") and self.main_win.winfo_exists():
            self.main_win.lift()
            return

        self.main_win = tk.Toplevel(self.login_win)
        self.main_win.title("Gerenciador de Senhas")
        self.main_win.geometry("700x420")
        self.main_win.config(bg="#f1f1f1")
        self.main_win.resizable(False, False)

        # lista de cadastrados - painel esquerdo
        frame_left = tk.Frame(self.main_win, bg="#f1f1f1")
        frame_left.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        tk.Label(frame_left, text="Senhas Salvas",
                 bg="#f1f1f1", font=("Arial", 12, "bold")).pack()

        scrollbar = tk.Scrollbar(frame_left)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = Listbox(frame_left, width=35, height=20,
                               font=("Arial", 11),
                               yscrollcommand=scrollbar.set)
        self.listbox.pack(side=tk.LEFT)
        scrollbar.config(command=self.listbox.yview)

        # painel direito - detalhes e ações
        frame_right = tk.Frame(self.main_win, bg="white", bd=2, relief="groove")
        frame_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        tk.Label(frame_right, text="Detalhes da Senha",
                 font=("Arial", 14, "bold"),
                 bg="white").pack(pady=8)

        # site
        tk.Label(frame_right, text="Site", bg="white").pack(anchor="w", padx=20)
        self.lbl_site = tk.Entry(frame_right, font=("Arial", 12))
        self.lbl_site.pack(fill=tk.X, padx=20, pady=5)

        # usuário
        tk.Label(frame_right, text="Usuário", bg="white").pack(anchor="w", padx=20)
        self.lbl_usuario = tk.Entry(frame_right, font=("Arial", 12))
        self.lbl_usuario.pack(fill=tk.X, padx=20, pady=5)

        # senha
        tk.Label(frame_right, text="Senha", bg="white").pack(anchor="w", padx=20)
        senha_frame = tk.Frame(frame_right, bg="white")
        senha_frame.pack(fill=tk.X, padx=20)

        self.lbl_senha = tk.Entry(senha_frame, font=("Arial", 12), show="•")
        self.lbl_senha.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=5)

        self.btn_toggle_main = tk.Button(
            command=self.toggle_senha_main
        )
        self.btn_toggle_main.pack(side=tk.LEFT, padx=5)

        # botões de ação
        btns = tk.Frame(frame_right, bg="white")
        btns.pack(pady=15)

        tk.Button(btns, text="Selecionar", width=18,
                  command=self.acao_selecionar).pack(pady=4)

        tk.Button(btns, text="Mostrar Senha", width=18,
                  command=self.acao_mostrar_senha).pack(pady=4)

        tk.Button(btns, text="Copiar Senha", width=18,
                  command=self.copiar_senha).pack(pady=4)

        tk.Button(btns, text="Excluir", width=18,
                  command=self.acao_excluir).pack(pady=4)

        tk.Button(btns, text="Atualizar Lista", width=18,
                  command=self.atualizar_lista).pack(pady=4)

        tk.Button(btns, text="Adicionar Nova", width=18,
                  command=self.voltar_para_login).pack(pady=4)

        self.atualizar_lista()

    def toggle_senha_main(self):
        self.mostrar_senha_main = not self.mostrar_senha_main
        if self.mostrar_senha_main:
            self.lbl_senha.config(show="")
            self.btn_toggle_main.config(text="Ocultar")
        else:
            self.lbl_senha.config(show="•")
            self.btn_toggle_main.config(text="Mostrar")

    def atualizar_lista(self):
        self.listbox.delete(0, END)
        for item in self.ger.listar_entradas():
            self.listbox.insert(END, item)

        self.lbl_site.delete(0, END)
        self.lbl_usuario.delete(0, END)
        self.lbl_senha.delete(0, END)

    def acao_selecionar(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione uma senha.")
            return

        indice = sel[0]
        self.ger.selecionar_entrada(indice)

        self.lbl_site.delete(0, END)
        self.lbl_usuario.delete(0, END)
        self.lbl_senha.delete(0, END)

        self.lbl_site.insert(0, self.ger.site)
        self.lbl_usuario.insert(0, self.ger.usuario)
        self.lbl_senha.insert(0, "********")

    def acao_mostrar_senha(self):
        if self.ger.indice_selecionado == -1:
            messagebox.showwarning("Aviso", "Selecione uma senha primeiro.")
            return
        senha = self.ger.mostrar_senha()
        self.lbl_senha.delete(0, END)
        self.lbl_senha.insert(0, senha)
        if not self.mostrar_senha_main:
            self.toggle_senha_main()

    def copiar_senha(self):
        if self.ger.indice_selecionado == -1:
            messagebox.showwarning("Aviso", "Selecione uma senha primeiro.")
            return
        senha = self.ger.mostrar_senha()
        self.main_win.clipboard_clear()
        self.main_win.clipboard_append(senha)
        messagebox.showinfo("Copiado", "Senha copiada!")

    def acao_excluir(self):
        if self.ger.indice_selecionado == -1:
            messagebox.showwarning("Aviso", "Selecione uma senha primeiro.")
            return
        if messagebox.askyesno("Confirmação", "Deseja excluir essa senha?"):
            msg = self.ger.excluir_entrada()
            messagebox.showinfo("Status", msg)
            self.atualizar_lista()

    def voltar_para_login(self):
        self.main_win.destroy()
        self.login_win.lift()


if __name__ == "__main__":
    ger = GerenciadorDeSenhas()
    Interface(ger)
