from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
import requests

app = Flask(__name__)
app.secret_key = "segredo123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"

db = SQLAlchemy(app)

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True)
    senha = db.Column(db.String(100))

class Jogo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    imagem = db.Column(db.String(500))
    user_id = db.Column(db.Integer)

# LOGIN / LOGOUT
@app.route("/")
def login():
    return render_template("login.html")

@app.route("/fazer_login", methods=["POST"])
def fazer_login():
    email = request.form["email"]
    senha = request.form["senha"]

    user = Usuario.query.filter_by(email=email, senha=senha).first()

    if user:
        session["user_id"] = user.id
        return redirect("/home")
    else:
        return "Login inválido!"

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# REGISTRO
@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/fazer_registro", methods=["POST"])
def fazer_registro():
    email = request.form["email"]
    senha = request.form["senha"]

    novo = Usuario(email=email, senha=senha)
    db.session.add(novo)
    db.session.commit()

    return redirect("/")

# HOME
@app.route("/home")
def home():
    if "user_id" not in session:
        return redirect("/")
    return render_template("home.html")

# PESQUISA DE JOGOS
@app.route("/search", methods=["POST"])
def search():
    if "user_id" not in session:
        return redirect("/")

    nome = request.form["nome"]
    API_KEY = "f25a61925b6b4fe1a5c089cf4cb0199f"

    url = f"https://api.rawg.io/api/games?search={nome}&key={API_KEY}"
    response = requests.get(url).json()

    resultados = []

    if "results" in response:
        for game in response["results"]:
            resultados.append({
                "nome": game["name"],
                "imagem": game["background_image"] if game["background_image"] else "",
            })

    return render_template("search.html", jogos=resultados)

# ADICIONAR À LISTA
@app.route("/add", methods=["POST"])
def add():
    if "user_id" not in session:
        return redirect("/")

    nome = request.form["nome"]
    imagem = request.form["imagem"]

    novo = Jogo(nome=nome, imagem=imagem, user_id=session["user_id"])
    db.session.add(novo)
    db.session.commit()

    return redirect("/lista")

# JOGAR DEPOIS
@app.route("/lista")
def lista():
    if "user_id" not in session:
        return redirect("/")

    jogos = Jogo.query.filter_by(user_id=session["user_id"]).all()
    return render_template("lista.html", jogos=jogos)

# REMOVER DA LISTA
@app.route("/remove", methods=["POST"])
def remove():
    if "user_id" not in session:
        return redirect("/")

    jogo_id = request.form.get("jogo_id")

    if not jogo_id:
        return "Erro: ID do jogo não fornecido.", 400

    jogo = Jogo.query.filter_by(id=jogo_id, user_id=session["user_id"]).first()

    if jogo:
        db.session.delete(jogo)
        db.session.commit()

    return redirect("/lista")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)