from flask import Flask, request, jsonify
import json, os
from datetime import datetime

app = Flask(__name__)
ARCHIVO_DB = 'clientes.json'

def cargar_db():
    if os.path.exists(ARCHIVO_DB):
        with open(ARCHIVO_DB, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def guardar_db(db):
    with open(ARCHIVO_DB, 'w', encoding='utf-8') as f:
        json.dump(db, f, indent=4, ensure_ascii=False)

@app.route('/')
def home():
    return jsonify({"status": "Servidor activo"})

@app.route('/validar', methods=['POST'])
def validar():
    data = request.json
    cliente_id = data.get('id')
    db = cargar_db()
    
    if cliente_id not in db:
        return jsonify({"ok": False, "msg": "No registrado"})
    
    lic = db[cliente_id]
    if not lic.get('activo', True):
        return jsonify({"ok": False, "msg": "SUSPENDIDO"})
    
    fecha_exp = datetime.strptime(lic['expira'], "%Y-%m-%d")
    if datetime.now() > fecha_exp:
        return jsonify({"ok": False, "msg": "Vencido"})
    
    dias = (fecha_exp - datetime.now()).days
    return jsonify({"ok": True, "msg": f"OK - {dias} dias", "dias": dias})

@app.route('/registrar', methods=['POST'])
def registrar():
    data = request.json
    db = cargar_db()
    db[data['id']] = {"activo": True, "expira": data['expira']}
    guardar_db(db)
    return jsonify({"ok": True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
