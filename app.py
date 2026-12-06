
from flask import Flask, render_template_string, request
import sqlite3

app = Flask(__name__)

STYLE = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Gemme EZ</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    min-height: 100vh;
    background: #1b1c20;
    color: white;
    font-family: Arial, sans-serif;
    display: flex;
    justify-content: center;
    align-items: center;
}
.container { width: 380px; max-width: 90%; }
.logo {
    text-align: center;
    font-size: 32px;
    font-weight: bold;
    margin-bottom: 38px;
    color: #168cff;
}
.heading {
    color: #168cff;
    font-size: 13px;
    font-weight: bold;
    margin-bottom: 9px;
}
label {
    display: block;
    color: #c4c4c4;
    font-size: 13px;
    margin: 14px 0 8px;
}
input {
    width: 100%;
    height: 43px;
    background: #30333b;
    border: none;
    outline: none;
    color: white;
    padding: 12px;
    font-size: 15px;
}
button {
    width: 270px;
    max-width: 100%;
    height: 48px;
    display: block;
    margin: 25px auto;
    border: none;
    color: white;
    font-size: 17px;
    background: linear-gradient(110deg, #08b9e9, #3267ff);
    cursor: pointer;
}
a { color: #168cff; text-decoration: none; font-size: 13px; }
.message { color: #ff7777; text-align: center; font-size: 13px; }
.links { text-align: center; margin-top: 20px; }
</style>
</head>
<body>
<div class="container">
<div class="logo">Gemme EZ</div>
PAGE_CONTENT
</div>
</body>
</html>
"""

def page(content, **context):
    return render_template_string(
        STYLE.replace("PAGE_CONTENT", content), **context
    )

def init_db():
    con = sqlite3.connect("users.db")
    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)
    con.commit()
    con.close()

@app.route("/")
def home():
    return page("""
    <div class="heading">GEMME EZ</div>
    <div class="links">
        <a href="/login">Se connecter</a><br><br>
        <a href="/register">Créer un compte</a>
    </div>
    """)

@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()

        if not name or not email:
            message = "Veuillez remplir tous les champs."
        else:
            con = sqlite3.connect("users.db")
            try:
                con.execute(
                    "INSERT INTO users (email, name) VALUES (?, ?)",
                    (email, name)
                )
                con.commit()
                print(
                    f"[REGISTER SUCCESS] Name: {name} | Email: {email}",
                    flush=True
                )
                message = "Compte créé avec succès !"
            except sqlite3.IntegrityError:
                message = "Cette adresse e-mail existe déjà."
            finally:
                con.close()

    return page("""
    <div class="heading">CRÉER UN COMPTE GEMME EZ</div>
    <form method="POST">
        <label>NOM</label>
        <input name="name" placeholder="Votre nom" required>
        <label>ADRESSE E-MAIL</label>
        <input name="email" type="email" placeholder="Adresse e-mail" required>
        <button type="submit">Créer un compte</button>
    </form>
    <p class="message">{{ message }}</p>
    <div class="links"><a href="/login">Déjà un compte ? Se connecter</a></div>
    """, message=message)

@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()

        con = sqlite3.connect("users.db")
        user = con.execute(
            """
            SELECT name, email FROM users
            WHERE email = ? AND lower(name) = lower(?)
            """,
            (email, name)
        ).fetchone()
        con.close()

        if user:
            print(
                f"[LOGIN SUCCESS] Name: {user[0]} | Email: {user[1]}",
                flush=True
            )
            message = "Bienvenue sur Gemme EZ !"
        else:
            print(
                f"[LOGIN FAILED] Name: {name} | Email: {email}",
                flush=True
            )
            message = "Nom ou adresse e-mail incorrect."

    return page("""
    <div class="heading">SE CONNECTER À GEMME EZ</div>
    <form method="POST">
        <label>NOM</label>
        <input name="name" placeholder="Votre nom" required>
        <label>ADRESSE E-MAIL</label>
        <input name="email" type="email" placeholder="Adresse e-mail" required>
        <button type="submit">Se connecter</button>
    </form>
    <p class="message">{{ message }}</p>
    <div class="links"><a href="/register">Créer un compte</a></div>
    """, message=message)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
