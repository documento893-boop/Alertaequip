from flask import Flask, request, redirect, session, url_for, render_template
import sqlite3
import bcrypt

app = Flask(__name__)
app.secret_key = "troque_essa_chave_depois"

DB_NAME = "equipamentos.db"

# =========================
# BANCO DE DADOS
# =========================
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            senha BLOB NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS equipamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            tag TEXT NOT NULL
        )
        """)

        conn.commit()

init_db()

# =========================
# LOGIN CHECK
# =========================
def logado():
    return session.get("logado") is True

# =========================
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        senha = request.form.get("senha", "").strip()

        if not usuario or not senha:
            return "Preencha todos os campos"

        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT senha FROM usuarios WHERE usuario = ?",
                (usuario,)
            )
            user = cursor.fetchone()

        if user is None:
            return "Usuário inválido"

        senha_db = user[0]

        if isinstance(senha_db, memoryview):
            senha_db = senha_db.tobytes()

        try:
            senha_ok = bcrypt.checkpw(
                senha.encode("utf-8"),
                senha_db
            )
        except Exception:
            return "Erro interno na validação da senha"

        if senha_ok:
            session.clear()
            session["logado"] = True
            session["usuario"] = usuario
            return redirect(url_for("home"))

        return "Senha incorreta"

    return render_template("login.html")


# =========================
# CADASTRO
# =========================
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        senha = request.form.get("senha", "").strip()

        if not usuario or not senha:
            return "Preencha todos os campos"

        senha_hash = bcrypt.hashpw(
            senha.encode("utf-8"),
            bcrypt.gensalt()
        )

        try:
            with sqlite3.connect(DB_NAME) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO usuarios (usuario, senha) VALUES (?, ?)",
                    (usuario, senha_hash)
                )
                conn.commit()

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            return "Usuário já existe"

    return render_template("cadastro.html")


# =========================
# DASHBOARD
# =========================
@app.route("/")
def home():

    if not logado():
        return redirect(url_for("login"))

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM equipamentos")
        total = cursor.fetchone()[0]

    return render_template(
        "dashboard.html",
        usuario=session.get("usuario"),
        total=total
    )


# =========================
# LISTAR EQUIPAMENTOS
# =========================
@app.route("/equipamentos")
def equipamentos():

    if not logado():
        return redirect(url_for("login"))

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM equipamentos")
        dados = cursor.fetchall()

    return render_template("equipamentos.html", equipamentos=dados)


# =========================
# ADD EQUIPAMENTO
# =========================
@app.route("/add", methods=["POST"])
def add():

    if not logado():
        return redirect(url_for("login"))

    nome = request.form.get("nome", "").strip()
    tag = request.form.get("tag", "").strip()

    if not nome or not tag:
        return redirect(url_for("equipamentos"))

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO equipamentos (nome, tag) VALUES (?, ?)",
            (nome, tag)
        )
        conn.commit()

    return redirect(url_for("equipamentos"))


# =========================
# EDITAR
# =========================
@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):

    if not logado():
        return redirect(url_for("login"))

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()

        if request.method == "POST":
            nome = request.form.get("nome", "").strip()
            tag = request.form.get("tag", "").strip()

            cursor.execute("""
                UPDATE equipamentos
                SET nome = ?, tag = ?
                WHERE id = ?
            """, (nome, tag, id))

            conn.commit()

            return redirect(url_for("equipamentos"))

        cursor.execute("SELECT * FROM equipamentos WHERE id = ?", (id,))
        eq = cursor.fetchone()

    if not eq:
        return "Equipamento não encontrado"

    return render_template("editar.html", eq=eq)


# =========================
# EXCLUIR
# =========================
@app.route("/excluir/<int:id>")
def excluir(id):

    if not logado():
        return redirect(url_for("login"))

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM equipamentos WHERE id = ?", (id,))
        conn.commit()

    return redirect(url_for("equipamentos"))


# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)