from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
DB_NAME = 'database.db'

# --------------------------
# Inicializar Base de Datos
# --------------------------
def init_db():
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Tabla usuarios
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT NOT NULL,
            tipo TEXT
        )
        ''')

        # Tabla reclamos
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS reclamos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_usuario INTEGER,
            asunto TEXT,
            descripcion TEXT,
            fecha TEXT,
            estado TEXT DEFAULT 'pendiente',
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
        )
        ''')

        # Tabla respuestas
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS respuestas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_reclamo INTEGER,
            contenido TEXT,
            fecha_respuesta TEXT,
            FOREIGN KEY (id_reclamo) REFERENCES reclamos(id)
        )
        ''')

        conn.commit()
        conn.close()

    # Usuario de prueba si no hay usuarios
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO usuarios (nombre, correo, tipo) VALUES (?, ?, ?)",
                    ("Jhoceney Quispe Quispe", "jhoceney@mail.com", "cliente"))
    conn.commit()
    conn.close()

init_db()

# --------------------------
# Rutas
# --------------------------
@app.route('/')
def index():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.id, r.asunto, r.estado, u.nombre 
        FROM reclamos r 
        JOIN usuarios u ON r.id_usuario = u.id
    ''')
    reclamos = cursor.fetchall()
    conn.close()
    return render_template('index.html', reclamos=reclamos)

@app.route('/agregar', methods=['GET', 'POST'])
def agregar_reclamo():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre FROM usuarios")
    usuarios = cursor.fetchall()

    if request.method == 'POST':
        id_usuario = request.form['usuario']
        asunto = request.form['asunto']
        descripcion = request.form['descripcion']
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("INSERT INTO reclamos (id_usuario, asunto, descripcion, fecha) VALUES (?, ?, ?, ?)",
                    (id_usuario, asunto, descripcion, fecha))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    conn.close()
    return render_template('agregar_reclamo.html', usuarios=usuarios)

@app.route('/ver/<int:id>', methods=['GET', 'POST'])
def ver_reclamo(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Reclamo
    cursor.execute("SELECT r.id, r.asunto, r.descripcion, r.estado, u.nombre FROM reclamos r JOIN usuarios u ON r.id_usuario = u.id WHERE r.id=?", (id,))
    reclamo = cursor.fetchone()

    # Respuestas
    cursor.execute("SELECT contenido, fecha_respuesta FROM respuestas WHERE id_reclamo=?", (id,))
    respuestas = cursor.fetchall()

    if request.method == 'POST':
        contenido = request.form['respuesta']
        fecha_respuesta = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("INSERT INTO respuestas (id_reclamo, contenido, fecha_respuesta) VALUES (?, ?, ?)",
                    (id, contenido, fecha_respuesta))
        # Cambiar estado a resuelto
        cursor.execute("UPDATE reclamos SET estado='resuelto' WHERE id=?", (id,))
        conn.commit()
        return redirect(url_for('ver_reclamo', id=id))

    conn.close()
    return render_template('ver_reclamo.html', reclamo=reclamo, respuestas=respuestas)

@app.route('/usuarios', methods=['GET', 'POST'])
def gestionar_usuarios():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        tipo = request.form['tipo']
        cursor.execute("INSERT INTO usuarios (nombre, correo, tipo) VALUES (?, ?, ?)",
                    (nombre, correo, tipo))
        conn.commit()
        return redirect(url_for('gestionar_usuarios'))

    cursor.execute("SELECT id, nombre, correo, tipo FROM usuarios")
    usuarios = cursor.fetchall()
    conn.close()
    return render_template('usuarios.html', usuarios=usuarios)

# --------------------------
# Ejecutar app
# --------------------------
if __name__ == '__main__':
    app.run(debug=True)
