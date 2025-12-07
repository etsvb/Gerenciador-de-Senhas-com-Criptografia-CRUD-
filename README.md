# Gerenciador de Senhas com Criptografia CRUD

---

Este é um projeto simples de Gerenciador de Senhas implementado em Python utilizando a biblioteca **tkinter** para a interface gráfica de usuário (GUI) e **sqlite3** para o banco de dados. As senhas são armazenadas de forma segura utilizando criptografia **Fernet**.

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54) ![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)

---

## Funcionalidades

O projeto implementa as operações básicas de CRUD (Create, Read, Update - neste caso, é mais um Save/Overwrite, mas a ideia é a mesma - e Delete) para gerenciar credenciais.

- Criptografia Forte: Todas as senhas são criptografadas com Fernet antes de serem salvas no banco de dados SQLite. A chave de criptografia é gerada uma única vez e armazenada no arquivo `chave.key`.
- Adicionar Senha (Create): Permite o cadastro de novas entradas de "E-mail", "Usuário" e "Senha" através da janela inicial.
- Listar Senhas (Read): Exibe todas as entradas salvas em uma lista na janela principal do gerenciador.
- Excluir Senha (Delete): Permite a remoção de uma entrada selecionada do banco de dados.
- Visualizar Senha: Exibe a senha descriptografada para a entrada selecionada.
- Copiar Senha: Copia a senha descriptografada para a área de transferência do sistema.

---

## Requisitos

Para rodar este projeto, você precisará ter o Python 3 instalado, além das seguintes bibliotecas:

- `tkinter`: Para a interface gráfica.
- `cryptography`: Para a funcionalidade de criptografia Fernet.

---

## Instalação de Dependências

Você pode instalar a biblioteca cryptography usando pip:

```python
pip install cryptography
```

**Como Rodar:**

1. Clone o repositório (se estiver no GitHub) ou salve o código em um arquivo chamado `crud.py`.

2. Execute o arquivo Python no seu terminal:

```python
python crud.py
```

3. Ao rodar pela primeira vez, dois arquivos serão criados automaticamente:

- `chave.key`: Contém a chave de criptografia Fernet. Mantenha este arquivo seguro! Sem ele, as senhas não podem ser descriptografadas.

- `senhas.db`: O banco de dados SQLite que armazena as entradas de sites, usuários e as senhas criptografadas.

4. A janela de **"Cadastro"** será aberta. Você pode adicionar uma nova credencial ou clicar em **"Abrir Gerenciador"** para ver as senhas já salvas.

---

## Estrutura do Código (`crud.py`)

O código está dividido em seções lógicas para gerenciar a criptografia, o banco de dados e a interface gráfica.

1. Funções de Criptografia

As funções usam a biblioteca `cryptography.fernet`:

- `gerar_chave()`: Cria e salva a chave Fernet em `chave.key`.

```python
def gerar_chave():
    chave = Fernet.generate_key()
    with open(ARQUIVO_CHAVE, "wb") as f:
        f.write(chave)
    return chave
```

- `carregar_chave()`: Carrega a chave ou gera uma nova se não existir.

```python
def carregar_chave():
    if os.path.exists(ARQUIVO_CHAVE):
        with open(ARQUIVO_CHAVE, "rb") as f:
            return f.read()
    return gerar_chave()
```

- `criptografar_senha(senha)`: Criptografa a string da senha.

```python
def criptografar_senha(senha):
    return CRIPTOGRAFADOR.encrypt(senha.encode()).decode()
```

- `descriptografar_senha(senha_cript)`: Descriptografa a senha para visualização.

```python
def descriptografar_senha(senha_cript):
    return CRIPTOGRAFADOR.decrypt(senha_cript.encode()).decode()
```

2. Funções do Banco de Dados SQLite

- `init_db()`: Cria a tabela se ela não existir.

```python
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

```

- `db_list_all()`: Retorna todas as entradas do banco.

```python
def db_list_all():
    conn = sqlite3.connect(ARQUIVO_BD)
    cur = conn.cursor()
    cur.execute("SELECT id, site, usuario, senha FROM senhas ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "site": r[1], "usuario": r[2], "senha": r[3]} for r in rows]

```

- `db_overwrite_all(dados)`: Deleta todos os registros e insere a lista de dados fornecida.

```python
def db_overwrite_all(dados):
    conn = sqlite3.connect(ARQUIVO_BD)
    cur = conn.cursor()
    cur.execute("DELETE FROM senhas")
    for d in dados:
        cur.execute("INSERT INTO senhas (site, usuario, senha) VALUES (?, ?, ?)",
                    (d["site"], d["usuario"], d["senha"]))
    conn.commit()
    conn.close()

```

- `db_delete_by_id(rowid)`: Deleta uma entrada com base no ID da linha.

```python
def db_delete_by_id(rowid):
    conn = sqlite3.connect(ARQUIVO_BD)
    cur = conn.cursor()
    cur.execute("DELETE FROM senhas WHERE id = ?", (rowid,))
    conn.commit()
    conn.close()

```

3. Classe GerenciadorDeSenhas

Esta classe manipula a lógica de negócios, funcionando como a camada de controle (Controller):

- Gerencia os dados internos (`self.dados`).
- Possui métodos para `adicionar_entrada()`, `listar_entradas()`, `selecionar_entrada()`, `mostrar_senha()`, e `excluir_entrada()`.

4. Classe Interface (Tkinter)

Esta classe gerencia a interface gráfica (View):

- `build_login_window()`: Cria a janela inicial de cadastro/login.

- `open_main_window()`: Cria e exibe a janela principal do gerenciador.

- Contém os métodos de ação (`acao_entrar`, `acao_selecionar`, etc.) que chamam os métodos da classe `GerenciadorDeSenhas`.

---

## Licença
![MIT](https://img.shields.io/badge/MIT-green?style=for-the-badge)

---

## Dupla:

```python
dupla = input("Digite o nome dos integrantes da dupla: ")
if (dupla == "Ericha Tainá", "Rejane Mendonça"):
  print("Parabéns! Vocês são as melhores.<3")

else:
  print("Não copiem o meu trabalho dnv, fofos<3")

```
