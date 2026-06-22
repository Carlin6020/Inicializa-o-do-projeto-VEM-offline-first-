import os
import sqlite3
import uuid
import sys
from flask import Flask, jsonify, request, send_from_directory
from werkzeug.utils import secure_filename

# Initialize Flask and configure paths using absolute paths
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
DATABASE_PATH = os.path.join(BASE_DIR, "database.db")
STATIC_FOLDER = os.path.join(BASE_DIR, "static")

app = Flask(__name__, static_folder=STATIC_FOLDER, static_url_path="/static")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB Upload Limit

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)

CATEGORIES = {"Trabalho", "Estudos", "Finanças", "Pessoal"}

def safe_print(text):
    """Prints text safely, replacing emojis if standard output doesn't support them (e.g. Windows CMD)."""
    try:
        print(text)
    except UnicodeEncodeError:
        text = text.replace("📥", "[IN]").replace("✅", "[OK]").replace("⚠️", "[WARN]")
        try:
            print(text)
        except UnicodeEncodeError:
            print(text.encode("ascii", errors="ignore").decode("ascii"))

def get_db():
    """Establishes and returns a database connection with dictionary row factory."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database with the files table schema, explicitly closing the connection."""
    conn = get_db()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS arquivos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_original TEXT NOT NULL,
                nome_customizado TEXT NOT NULL,
                tamanho_kb INTEGER NOT NULL,
                extensao TEXT NOT NULL,
                categoria TEXT NOT NULL,
                descricao TEXT,
                caminho_salvo TEXT NOT NULL,
                data_indexacao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    finally:
        conn.close()

# Run DB initialization
init_db()

@app.route("/")
def index():
    """Serves the static index.html entry point."""
    return app.send_static_file("index.html")

def save_physical_file(file):
    """Saves the uploaded file with a safe, unique name and returns the size and saved name."""
    orig_name = file.filename
    ext = os.path.splitext(orig_name)[1].lower()
    base_name = secure_filename(os.path.splitext(orig_name)[0])
    
    if not base_name:
        base_name = "arquivo"
        
    unique_name = f"{base_name}_{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    
    file.save(filepath)
    size_kb = max(1, os.path.getsize(filepath) // 1024)
    return unique_name, size_kb, ext

@app.route("/api/arquivos", methods=["POST"])
def upload_file():
    """Endpoint to upload a file and save its metadata."""
    if "file" not in request.files:
        return jsonify({"error": "Nenhum arquivo enviado"}), 400
        
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "Nome do arquivo vazio"}), 400

    categoria = request.form.get("categoria", "").strip()
    if categoria not in CATEGORIES:
        return jsonify({"error": f"Categoria inválida. Use uma das seguintes: {', '.join(CATEGORIES)}"}), 400

    desc = request.form.get("descricao", "").strip()
    nome_custom = request.form.get("nome_customizado", "").strip()
    
    safe_print(f"📥 Catalogando metadados de: \"{file.filename}\"...")
    
    saved_name, size_kb, ext = save_physical_file(file)
    if not nome_custom:
        nome_custom = os.path.splitext(file.filename)[0]

    conn = get_db()
    try:
        cursor = conn.execute(
            """INSERT INTO arquivos (nome_original, nome_customizado, tamanho_kb, extensao, categoria, descricao, caminho_salvo)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (file.filename, nome_custom, size_kb, ext, categoria, desc, saved_name)
        )
        file_id = cursor.lastrowid
        conn.commit()
    finally:
        conn.close()

    safe_print(f"✅ Registro {file_id} salvo com sucesso no banco SQLite")
    return jsonify({
        "id": file_id,
        "nome_original": file.filename,
        "nome_customizado": nome_custom,
        "tamanho_kb": size_kb,
        "extensao": ext,
        "categoria": categoria,
        "descricao": desc,
        "data_indexacao": "Recém indexado"
    }), 201

@app.route("/api/arquivos", methods=["GET"])
def list_files():
    """Lists all files in the catalog, ordered by latest date first."""
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT id, nome_original, nome_customizado, tamanho_kb, extensao, categoria, descricao, data_indexacao "
            "FROM arquivos ORDER BY data_indexacao DESC"
        ).fetchall()
        result = [dict(row) for row in rows]
    finally:
        conn.close()
        
    return jsonify(result)

@app.route("/api/arquivos/<int:file_id>", methods=["DELETE"])
def delete_file(file_id):
    """Deletes a file entry and removes the physical file from disk."""
    conn = get_db()
    try:
        row = conn.execute("SELECT caminho_salvo FROM arquivos WHERE id = ?", (file_id,)).fetchone()
        if not row:
            return jsonify({"error": "Arquivo não encontrado"}), 404
            
        caminho_salvo = row["caminho_salvo"]
        conn.execute("DELETE FROM arquivos WHERE id = ?", (file_id,))
        conn.commit()
    finally:
        conn.close()

    # Physically delete the file
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], caminho_salvo)
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception as e:
        safe_print(f"⚠️ Erro ao remover arquivo físico: {e}")

    return jsonify({"status": "success", "message": "Registro e arquivo físico removidos com sucesso."})

@app.route("/api/arquivos/download/<int:file_id>", methods=["GET"])
def download_file(file_id):
    """Serves the cataloged file for downloading or inline viewing."""
    conn = get_db()
    try:
        row = conn.execute("SELECT caminho_salvo, nome_original FROM arquivos WHERE id = ?", (file_id,)).fetchone()
        if not row:
            return jsonify({"error": "Arquivo não encontrado"}), 404
            
        caminho_salvo = row["caminho_salvo"]
        nome_original = row["nome_original"]
    finally:
        conn.close()

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        caminho_salvo,
        download_name=nome_original,
        as_attachment=False
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
