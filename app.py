from flask import Flask, render_template, jsonify, request
from database.db import obtenerPokemones, obtenerMovimientos, obtenerHabilidades, buscarParejas

app = Flask(__name__)


@app.route("/")
def inicio():
    return render_template("index.html", pokemones=obtenerPokemones())


@app.route("/api/movimientos/<int:id_pokemon>")
def api_movimientos(id_pokemon):
    return jsonify(obtenerMovimientos(id_pokemon))


@app.route("/api/habilidades/<int:id_pokemon>")
def api_habilidades(id_pokemon):
    return jsonify(obtenerHabilidades(id_pokemon))


@app.route("/api/crianza/<int:id_pokemon>")
def api_crianza(id_pokemon):
    habilidad = request.args.get("habilidad", "").replace(" (Oculta)", "").strip() or None
    movimientos = request.args.getlist("movimiento")
    return jsonify(buscarParejas(id_pokemon, habilidad, movimientos))


if __name__ == "__main__":
    app.run(debug=True)