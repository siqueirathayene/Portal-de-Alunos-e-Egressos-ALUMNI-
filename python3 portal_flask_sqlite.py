!pip install pyngrok --quiet
from flask import Flask, request, render_template_string, send_from_directory, redirect, url_for
from pyngrok import ngrok
import sqlite3
import os

app = Flask(__name__)

# --- Pasta para armazenar PDFs ---
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- Banco SQLite ---
DB_FILE = "curriculos.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS inscritos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL,
            area TEXT,
            resumo TEXT,
            arquivo_pdf TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- HTML ---
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Portal de Inscrições</title>
<style>
body { font-family:"Times New Roman", serif; font-size:10pt; margin:20px; }
h2 { font-weight:bold; }
form { background:#fff; padding:20px; border-radius:8px; box-shadow:0 4px 10px rgba(0,0,0,0.05); }
label { font-weight:bold; margin-top:8px; display:block; }
input, textarea { width:100%; padding:6px; margin-bottom:12px; border:1px solid #000; border-radius:4px; }
button { background:#000; color:#fff; padding:6px 12px; border:none; border-radius:4px; cursor:pointer; }
button:hover { background:#222; }
ul { list-style:none; padding-left:0; }
</style>
</head>
<body>
<h2>Inscrição e Encaminhamento de Currículos</h2>

<form method="post" enctype="multipart/form-data">
    <label>Nome completo:</label>
    <input type="text" name="nome" required>
    <label>E-mail:</label>
    <input type="email" name="email" required>
    <label>Área de interesse:</label>
    <input type="text" name="area">
    <label>Resumo profissional:</label>
    <textarea name="resumo"></textarea>
    <label>Currículo (PDF):</label>
    <input type="file" name="arquivo_pdf" accept="application/pdf">
    <button type="submit">Enviar currículo</button>
</form>

<h3>Currículos enviados:</h3>
<ul>
{% for inscrito in inscritos %}
    <li>{{ inscrito[1] }} - 
        {% if inscrito[5] %}
            <a href="/uploads/{{ inscrito[5] }}" target="_blank">Download PDF</a>
        {% else %}
            Sem PDF
        {% endif %}
    </li>
{% endfor %}
</ul>
</body>
</html>
'''

# --- Rotas ---
@app.route("/", methods=["GET", "POST"])
def index():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    if request.method == "POST":
        nome = request.form.get("nome")
        email = request.form.get("email")
        area = request.form.get("area")
        resumo = request.form.get("resumo")
        arquivo = request.files.get("arquivo_pdf")
        arquivo_nome = None
        if arquivo and arquivo.filename != "":
            arquivo_nome = arquivo.filename
            arquivo.save(os.path.join(app.config["UPLOAD_FOLDER"], arquivo_nome))
        c.execute('INSERT INTO inscritos (nome,email,area,resumo,arquivo_pdf) VALUES (?,?,?,?,?)',
                  (nome,email,area,resumo,arquivo_nome))
        conn.commit()
        return redirect(url_for("index"))
    c.execute("SELECT * FROM inscritos")
    inscritos = c.fetchall()
    conn.close()
    return render_template_string(HTML_TEMPLATE, inscritos=inscritos)

@app.route("/uploads/<path:filename>")
def download_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)

# --- Iniciar servidor Flask com ngrok ---
public_url = ngrok.connect(5000)
print(f"Servidor Flask exposto em: {public_url}")
app.run(port=5000)
