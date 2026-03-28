import sqlite3
import os
from flask import Flask, render_template
from flask import request, redirect
from flask import session



#Este código crea una “tabla” donde se guardan tus artículos
def crear_db():
    conn = sqlite3.connect("blog.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        contenido TEXT NOT NULL,
        imagen TEXT
    )
    """)
    conn.commit()
    conn.close()


def insertar_post(titulo, contenido, imagen):
    conn = sqlite3.connect("blog.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO posts (titulo, contenido, imagen) VALUES (?, ?, ?)",
        (titulo, contenido, imagen)
    )

    conn.commit()
    conn.close()

def obtener_posts():
    conn = sqlite3.connect("blog.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM posts")
    posts = cursor.fetchall()

    conn.close()
    return posts

def obtener_post(id):
    conn = sqlite3.connect("blog.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM posts WHERE id=?", (id,))
    post = cursor.fetchone()

    conn.close()
    return post

def eliminar_post(id):
    conn = sqlite3.connect("blog.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM posts WHERE id=?", (id,))

    conn.commit()
    conn.close()

USUARIO = "admin"
PASSWORD = "1234"

app = Flask(__name__)
app.secret_key = "mi_clave_secreta"

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

posts = [
    {
        "id": 1,
        "titulo": "Sistema de biblioteca en Python",
        "contenido": "Aprende a crear un sistema usando clases paso a paso."
    },
    {
        "id": 2,
        "titulo": "Errores comunes en Python",
        "contenido": "Soluciones a errores típicos cuando estás aprendiendo."
    }
]

@app.route("/")
def inicio():
    posts = obtener_posts()
    return render_template("index.html", posts=posts)

@app.route("/post/<int:id>")
def post(id):
    post = obtener_post(id)
    return render_template("post.html", post=post)

@app.route("/crear", methods=["GET", "POST"])
def crear():
    if "usuario" not in session:
        return redirect("/login")

    if request.method == "POST":
        titulo = request.form["titulo"]
        contenido = request.form["contenido"]

        archivo = request.files.get("imagen")
        nombre_imagen = None

        if archivo and archivo.filename != "":
            ruta = os.path.join(app.config["UPLOAD_FOLDER"], archivo.filename)
            archivo.save(ruta)
            nombre_imagen = archivo.filename

        insertar_post(titulo, contenido, nombre_imagen)

        return redirect("/")

    return render_template("crear.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        password = request.form["password"]

        if usuario == USUARIO and password == PASSWORD:
            session["usuario"] = usuario
            return redirect("/")
        else:
            return "Credenciales incorrectas"

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect("/")

@app.route("/eliminar/<int:id>")
def eliminar(id):
    if "usuario" not in session:
        return redirect("/login")

    eliminar_post(id)
    return redirect("/")

if __name__ == "__main__":
    crear_db()
    app.run(debug=True)