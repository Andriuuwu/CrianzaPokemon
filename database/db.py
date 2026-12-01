import csv
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, SmallInteger, Text, Integer, select
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

# ---------- Conexión ----------
url = URL.create(
    "postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASS"),
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", 5433)),
    database=os.getenv("DB_NAME", "cc3201"),
)
motor = create_engine(url)
SesionLocal = sessionmaker(bind=motor)
Base = declarative_base()
PROYECTO, AUX = {"schema": "proyecto"}, {"schema": "aux"}


# ---------- Tablas ----------
class Especie(Base):
    __tablename__, __table_args__ = "especie", PROYECTO
    id_especie = Column("species_id", SmallInteger, primary_key=True)
    nombre = Column("name", Text)


class NombreMovimiento(Base):
    __tablename__, __table_args__ = "move_name", PROYECTO
    id_movimiento = Column("move_id", SmallInteger, primary_key=True)
    nombre = Column("name", Text)


class NombreHabilidad(Base):
    __tablename__, __table_args__ = "hability", PROYECTO
    id_habilidad = Column("hability_id", SmallInteger, primary_key=True)
    nombre = Column("name", Text)


class PokemonAux(Base):                      # una fila por forma (Raichu, Raichu Alola...)
    __tablename__, __table_args__ = "pokemon", AUX
    id = Column(Integer, primary_key=True)
    identificador = Column("identifier", Text)
    id_especie = Column("species_id", Integer)
    es_predeterminado = Column("is_default", Integer)


class MovimientoPokemon(Base):
    __tablename__, __table_args__ = "pokemon_moves", AUX
    id_pokemon = Column("pokemon_id", Integer, primary_key=True)
    id_grupo_version = Column("version_group_id", Integer, primary_key=True)
    id_movimiento = Column("move_id", Integer, primary_key=True)
    id_metodo = Column("method_id", Integer, primary_key=True)


class HabilidadPokemon(Base):
    __tablename__, __table_args__ = "pokemon_abilities", AUX
    id_pokemon = Column("pokemon_id", Integer, primary_key=True)
    id_habilidad = Column("ability_id", Integer, primary_key=True)
    es_oculta = Column("is_hidden", Integer)
    ranura = Column("slot", Integer)         # 1 y 2 normales, 3 oculta


class GrupoHuevoEspecie(Base):
    __tablename__, __table_args__ = "pokemon_egg_groups", AUX
    id_especie = Column("species_id", Integer, primary_key=True)
    id_grupo_huevo = Column("egg_group_id", Integer, primary_key=True)


# ---------- Datos locales de pokemon_species.csv ----------
_SPECIES = None   # {id_especie: (evoluciona_de, tasa_genero)}
_HIJOS = None     # {id_especie: [id_evoluciones_directas]}


def _cargarEspecies():
    global _SPECIES, _HIJOS
    if _SPECIES is not None:
        return
    candidatos = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "pokemon_species.csv"),
        "pokemon_species.csv",
    ]
    ruta = next((r for r in candidatos if os.path.exists(r)), None)
    if ruta is None:
        raise FileNotFoundError(
            "Falta 'database/pokemon_species.csv'. Descárgalo desde PokeAPI "
            "(data/v2/csv/pokemon_species.csv) y guárdalo junto a db.py."
        )
    datos, hijos = {}, {}
    with open(ruta, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            id_esp = int(r["id"])
            prev = int(r["evolves_from_species_id"]) if r["evolves_from_species_id"] else None
            tasa = int(r["gender_rate"])
            datos[id_esp] = (prev, tasa)
            if prev is not None:
                hijos.setdefault(prev, []).append(id_esp)
    _SPECIES, _HIJOS = datos, hijos


def _evolucionaDe(id_especie):
    _cargarEspecies()
    return _SPECIES.get(id_especie, (None, 4))[0]


def _tasaGenero(id_especie):
    _cargarEspecies()
    return _SPECIES.get(id_especie, (None, 4))[1]


def _lineaEvolutiva(id_especie):
    """Todos los species_id de la línea evolutiva (raíz y descendientes)."""
    _cargarEspecies()
    raiz = id_especie
    while (prev := _evolucionaDe(raiz)) is not None:
        raiz = prev
    linea, pila = set(), [raiz]
    while pila:
        actual = pila.pop()
        if actual not in linea:
            linea.add(actual)
            pila.extend(_HIJOS.get(actual, ()))
    return linea


# ---------- Constantes (Gen 8 es la última generación con guardería) ----------
ULTIMA_ESPECIE = 905       # Enamorus; 906+ es Gen 9 y queda fuera

# Juegos con crianza estándar Gen 6-8 (confirmados con datos en aux.pokemon_moves):
VERSIONES = {
    20: ("Espada / Escudo", "Galar"),
    23: ("Diamante Brillante / Perla Reluciente", "Sinnoh"),
    18: ("Ultrasol / Ultraluna", "Alola"),
    17: ("Sol / Luna", "Alola"),
    16: ("Rubí Omega / Zafiro Alfa", "Hoenn"),
    15: ("X / Y", "Kalos"),
}
REGIONES = ("alola", "galar")
SUFIJOS_EXCLUIDOS = (
    "-cap", "totem", "-zen", "-mega", "-gmax", "-primal",
    "-starter", "-eternamax", "-battle-bond", "-ash",
)

NIVEL, HUEVO, TUTOR, MT = 1, 2, 3, 4
RANGO = {NIVEL: 0, MT: 1, TUTOR: 2, HUEVO: 3}
NOMBRE_METODO = {NIVEL: "nivel", MT: "MT", TUTOR: "tutor", HUEVO: "huevo"}
GRUPO_DITTO, GRUPO_SIN_DESCUBRIR = 13, 15
ID_DITTO, ID_PHIONE, ID_MANAPHY, ID_PLACAJE_ELECTRICO = 132, 489, 490, 344
LINEA_PICHU = {172, 25, 26}

HEMBRA, MACHO, SIN_GENERO, CUALQUIERA, NINGUNO = "Hembra (♀)", "Macho (♂)", "Sin género", "Cualquiera", "Ninguno"
PIEDRA_ETERNA, BOLALUMINOSA = "Piedra Eterna", "Bolaluminosa"

# Bebé -> evolución fértil que debe criar (los bebés son "Sin descubrir")
BEBES = {
    172: 25, 173: 35, 174: 39, 175: 176, 236: 106, 238: 124, 239: 125, 240: 126,
    298: 183, 360: 202, 406: 315, 433: 358, 438: 185, 439: 122, 440: 113,
    446: 143, 447: 448, 458: 226, 848: 849,
}
# En Gen 6-8 estos 9 bebés exigen incienso (solo si se pide el bebé; sin él nace la 2.ª etapa)
INCIENSOS = {
    298: "Incienso Marino", 360: "Incienso Suave", 406: "Incienso Floral",
    433: "Incienso Puro", 438: "Incienso Roca", 439: "Incienso Raro",
    440: "Incienso Duplo", 446: "Incienso Lento", 458: "Incienso Acua",
}
# Evoluciones que solo existen desde una forma de Galar (la forma base nace de Galar)
EVOLUCIONES_GALAR = {862, 863, 864, 865, 866, 867}
# Especies base cuya forma nativa en Galar / Alola es regional (su forma estándar exige Piedra Eterna ahí)
BASES_NATIVAS_GALAR = {52, 77, 79, 83, 122, 222, 263, 554, 562, 618}
BASES_NATIVAS_ALOLA = {19, 27, 37, 50, 52, 74, 88}
# Macho -> hembra que también puede producirlo (50 %)
CONTRAPARTES = {32: 29, 313: 314}


# ---------- Utilidades ----------
def _estaExcluido(identificador):
    ident = identificador or ""
    return any(s in ident for s in SUFIJOS_EXCLUIDOS)


def _region(identificador):
    ident = identificador or ""
    if _estaExcluido(ident):
        return None
    partes = ident.split("-")
    return next((r for r in REGIONES if r in partes[1:]), None)


def _nombre(especie, identificador):
    r = _region(identificador)
    return f"{especie} ({r.title()})" if r else especie


def _nombreForma(sesion, p):
    return _nombre(sesion.get(Especie, p.id_especie).nombre, p.identificador)


def _esValido(p):
    """Gen 1-8 y solo formas por defecto o regionales válidas de Alola/Galar."""
    if p.id_especie > ULTIMA_ESPECIE or _estaExcluido(p.identificador):
        return False
    return p.es_predeterminado == 1 or _region(p.identificador) is not None


def _forma(sesion, id_especie, region):
    filas = sesion.query(PokemonAux).filter(PokemonAux.id_especie == id_especie).all()
    if region:
        for f in filas:
            if _region(f.identificador) == region:
                return f
    return next((f for f in filas if f.es_predeterminado == 1), None)


def _genero(id_especie):
    """'ambos' | 'macho' (solo ♂) | 'hembra' (solo ♀) | 'sin_genero'."""
    return {-1: "sin_genero", 0: "macho", 8: "hembra"}.get(_tasaGenero(id_especie), "ambos")


def _regionObjetivo(p):
    """Región de la línea que se quiere criar (None si es la forma estándar)."""
    return _region(p.identificador) or ("galar" if p.id_especie in EVOLUCIONES_GALAR else None)


def _linea(sesion, p):
    """(base, criador, requiere_incienso): qué nace del huevo y qué Pokémon cría en Guardería."""
    region = _regionObjetivo(p)
    raiz = p.id_especie
    while (prev := _evolucionaDe(raiz)) is not None:
        raiz = prev

    if p.id_especie in INCIENSOS:
        criador = _forma(sesion, BEBES[p.id_especie], region)
        return p, criador, True

    if raiz in INCIENSOS:
        segunda = _forma(sesion, BEBES[raiz], region)
        return segunda, segunda, False

    if raiz in BEBES:
        base = _forma(sesion, raiz, region)
        criador = _forma(sesion, BEBES[raiz], region)
        return base, criador, False

    base = _forma(sesion, raiz, region)
    return base, base, False


def _requierePiedraEterna(base, region_juego):
    reg_base = _region(base.identificador)
    if region_juego == "Galar":
        return reg_base == "alola" or (reg_base is None and base.id_especie in BASES_NATIVAS_GALAR)
    if region_juego == "Alola":
        return reg_base is None and base.id_especie in BASES_NATIVAS_ALOLA
    return False


def _grupos(sesion, id_especie):
    return [g for (g,) in sesion.query(GrupoHuevoEspecie.id_grupo_huevo)
            .filter(GrupoHuevoEspecie.id_especie == id_especie)]


def _habilidades(sesion, id_pokemon):
    """{nombre: (ranura, oculta)}"""
    filas = (sesion.query(NombreHabilidad.nombre, HabilidadPokemon.ranura, HabilidadPokemon.es_oculta)
             .join(HabilidadPokemon, HabilidadPokemon.id_habilidad == NombreHabilidad.id_habilidad)
             .filter(HabilidadPokemon.id_pokemon == id_pokemon).all())
    return {n: (r, bool(o)) for n, r, o in filas}


def _movimientos(sesion, ids, vg):
    """{movimiento: {métodos}} en el juego `vg` para esos Pokémon."""
    filas = (sesion.query(NombreMovimiento.nombre, MovimientoPokemon.id_metodo)
             .join(MovimientoPokemon, MovimientoPokemon.id_movimiento == NombreMovimiento.id_movimiento)
             .filter(MovimientoPokemon.id_pokemon.in_(list(ids)), MovimientoPokemon.id_grupo_version == vg)
             .distinct().all())
    res = {}
    for mov, met in filas:
        res.setdefault(mov, set()).add(met)
    return res


def _padres(sesion, grupos, movs, vg, linea=()):
    """Machos que comparten Grupo Huevo y conocen alguno de `movs` en el juego `vg`.
    Incluye a los de la propia línea evolutiva (`linea`): una evolución puede saber por nivel/MT
    un movimiento que la primera etapa solo obtiene por huevo. Pero si ese macho solo lo sabe
    por huevo, no sirve (ya habría que haberlo criado antes), así que se descarta."""
    filas = (sesion.query(PokemonAux.id, PokemonAux.id_especie, PokemonAux.identificador,
                          PokemonAux.es_predeterminado, Especie.nombre,
                          NombreMovimiento.nombre, MovimientoPokemon.id_metodo)
             .join(Especie, Especie.id_especie == PokemonAux.id_especie)
             .join(GrupoHuevoEspecie, GrupoHuevoEspecie.id_especie == PokemonAux.id_especie)
             .join(MovimientoPokemon, MovimientoPokemon.id_pokemon == PokemonAux.id)
             .join(NombreMovimiento, NombreMovimiento.id_movimiento == MovimientoPokemon.id_movimiento)
             .filter(GrupoHuevoEspecie.id_grupo_huevo.in_(grupos),
                     MovimientoPokemon.id_grupo_version == vg,
                     NombreMovimiento.nombre.in_(list(movs)),
                     PokemonAux.id_especie <= ULTIMA_ESPECIE)
             .distinct().all())
    res = {}
    for id_p, id_esp, ident, es_def, esp, mov, met in filas:
        if _estaExcluido(ident) or not (es_def == 1 or _region(ident)):
            continue
        if _genero(id_esp) not in ("ambos", "macho"):
            continue
        if id_esp in linea and met == HUEVO:
            continue
        res.setdefault(id_p, {"nombre": _nombre(esp, ident), "movs": {}})["movs"].setdefault(mov, set()).add(met)
    return list(res.values())


def _madres(sesion, criador, region, huevo, vg):
    """Posibles madres: el criador y las demás etapas fértiles de su línea (que puedan ser hembra).
    `movs` = movimientos de `huevo` que esa etapa sabe por nivel/MT/tutor (el método huevo no cuenta:
    sería circular). Las etapas que no existen en el juego `vg` se descartan."""
    madres = []
    for id_esp in sorted(_lineaEvolutiva(criador.id_especie)):
        forma = criador if id_esp == criador.id_especie else _forma(sesion, id_esp, region)
        if forma is None or not _esValido(forma) or _genero(id_esp) not in ("ambos", "hembra"):
            continue
        grupos = _grupos(sesion, id_esp)
        if not grupos or GRUPO_SIN_DESCUBRIR in grupos:
            continue
        todos = _movimientos(sesion, {forma.id}, vg)
        if not todos:                       # no existe en este juego
            continue
        movs = {m: ms - {HUEVO} for m, ms in todos.items() if m in huevo and ms - {HUEVO}}
        madres.append({"forma": forma, "grupos": grupos, "movs": movs})
    return madres


def _enVersion(vg):
    return (select(PokemonAux.id_especie)
            .join(MovimientoPokemon, MovimientoPokemon.id_pokemon == PokemonAux.id)
            .where(MovimientoPokemon.id_grupo_version == vg))


def _compatibles(sesion, grupos, vg):
    filas = (sesion.query(Especie.id_especie, Especie.nombre)
             .join(GrupoHuevoEspecie, GrupoHuevoEspecie.id_especie == Especie.id_especie)
             .filter(GrupoHuevoEspecie.id_grupo_huevo.in_(grupos),
                     Especie.id_especie.in_(_enVersion(vg)))
             .distinct().order_by(Especie.nombre).all())
    return [n for i, n in filas if i != ID_DITTO and _genero(i) in ("ambos", "macho")]


def _costo(padre, movs):
    return sum(RANGO[min(padre["movs"][m], key=RANGO.get)] for m in movs)


def _ficha(pokemon, genero, habilidad=CUALQUIERA, movs=None, objeto=NINGUNO):
    return {"pokemon": pokemon, "genero": genero, "habilidad": habilidad,
            "movimientos": movs or [CUALQUIERA], "objeto": objeto}


def _pareja(metodo, p1, p2, notas=()):
    return {"metodo": metodo, "progenitor1": p1, "progenitor2": p2, "notas": list(notas)}


def _version(sesion, ids):
    """Juego más reciente donde existen TODOS los Pokémon de `ids` (None si no hay)."""
    filas = (sesion.query(MovimientoPokemon.id_pokemon, MovimientoPokemon.id_grupo_version)
             .filter(MovimientoPokemon.id_pokemon.in_(list(ids)),
                     MovimientoPokemon.id_grupo_version.in_(list(VERSIONES)))
             .distinct().all())
    for vg in VERSIONES:
        if {i for i, v in filas if v == vg} >= set(ids):
            return vg
    return None


# ---------- Listas para la interfaz ----------
def obtenerPokemones():
    sesion = SesionLocal()
    try:
        filas = (sesion.query(PokemonAux.id, PokemonAux.identificador, PokemonAux.es_predeterminado, Especie.nombre)
                 .join(Especie, Especie.id_especie == PokemonAux.id_especie)
                 .filter(PokemonAux.id_especie <= ULTIMA_ESPECIE)
                 .filter(PokemonAux.id.in_(select(MovimientoPokemon.id_pokemon)
                                           .where(MovimientoPokemon.id_grupo_version.in_(list(VERSIONES)))))
                 .all())
    finally:
        sesion.close()
    vistos, lista = set(), []
    for i, ident, d, n in filas:
        if _estaExcluido(ident) or not (d == 1 or _region(ident)):
            continue
        nom = _nombre(n, ident)
        if nom not in vistos:
            vistos.add(nom)
            lista.append({"id": i, "nombre": nom})
    return sorted(lista, key=lambda x: x["nombre"])


def obtenerMovimientos(id_pokemon):
    """Movimientos legales del Pokémon y de la forma que nace del huevo, en el juego donde se cría."""
    sesion = SesionLocal()
    try:
        p = sesion.get(PokemonAux, id_pokemon)
        if p is None or not _esValido(p):
            return []
        base, criador, _ = _linea(sesion, p)
        vg = _version(sesion, {p.id, base.id, criador.id})
        if vg is None:
            return []
        nombres = set(_movimientos(sesion, {p.id, base.id}, vg))
        if p.id_especie in LINEA_PICHU:
            vt = sesion.get(NombreMovimiento, ID_PLACAJE_ELECTRICO)
            if vt:
                nombres.add(vt.nombre)
    finally:
        sesion.close()
    return sorted(nombres)


def obtenerHabilidades(id_pokemon):
    sesion = SesionLocal()
    try:
        habs = _habilidades(sesion, id_pokemon)
    finally:
        sesion.close()
    return [{"nombre": n, "oculta": o} for n, (r, o) in sorted(habs.items(), key=lambda x: x[1])]


# ---------- Crianza ----------
def buscarParejas(id_pokemon, habilidad=None, movimientos=None, limite=8):
    movimientos = list(dict.fromkeys(movimientos or []))
    avisos = []

    def error(msg):
        return {"error": msg, "parejas": [], "avisos": avisos}

    sesion = SesionLocal()
    try:
        # 1) Validar objetivo
        p = sesion.get(PokemonAux, id_pokemon)
        if p is None or not _esValido(p):
            return error("Este Pokémon no está disponible (solo 1.ª a 8.ª generación).")
        if p.id_especie == ID_DITTO:
            return error("Ditto no puede obtenerse de huevos.")
        if p.id_especie == ID_MANAPHY:
            return error("Manaphy no nace de huevos: criarlo con Ditto produce Phione.")

        # 2) Qué nace del huevo y quién cría
        base, criador, usa_incienso = _linea(sesion, p)
        grupos = _grupos(sesion, criador.id_especie)
        if not grupos or GRUPO_SIN_DESCUBRIR in grupos:
            return error("Este Pokémon no puede criar (grupo huevo 'Sin descubrir').")

        # Juego donde ocurre la crianza: el más reciente (Gen 6-8) con todos los involucrados
        vg = _version(sesion, {p.id, base.id, criador.id})
        if vg is None:
            return error("No existe un juego con crianza estándar (Gen 6-8) donde estén este Pokémon y su línea.")
        juego, region_juego = VERSIONES[vg]
        avisos.append(f"Crianza en Pokémon {juego} (región de {region_juego}): es el juego más reciente "
                      f"con guardería donde se puede obtener.")

        nom_base, nom_criador = _nombreForma(sesion, base), _nombreForma(sesion, criador)
        if base.id != p.id:
            avisos.append(f"Del huevo nace {nom_base}.")

        reg_obj = _region(p.identificador)
        if reg_obj and not _region(base.identificador) and reg_obj != region_juego.lower():
            avisos.append(f"Su forma regional no nace del huevo: {nom_base} debe evolucionar en {reg_obj.title()}.")
        elif p.id_especie == 110 and reg_obj is None and region_juego == "Galar":
            avisos.append("En Galar, Koffing evoluciona a Weezing (Galar): para Weezing estándar debe evolucionar fuera de Galar.")

        # Objetos obligatorios: Incienso (si pidió el bebé) o Piedra Eterna (si es forma no nativa)
        objeto1, objeto2 = NINGUNO, NINGUNO
        if usa_incienso:
            objeto1 = INCIENSOS[base.id_especie]
            avisos.append(f"{nom_base} solo nace si {nom_criador} lleva {objeto1}.")
        elif _requierePiedraEterna(base, region_juego):
            objeto1 = PIEDRA_ETERNA
            avisos.append(f"En {region_juego}, {nom_criador} debe llevar {PIEDRA_ETERNA} para que el huevo nazca como {nom_base}.")

        genero = _genero(criador.id_especie)
        solo_ditto = genero in ("macho", "sin_genero")
        g1 = {"macho": MACHO, "sin_genero": SIN_GENERO}.get(genero, HEMBRA)
        if solo_ditto and base.id_especie in CONTRAPARTES:
            avisos.append(f"{nom_criador} es solo macho: cría con Ditto o nace al 50 % desde su contraparte hembra.")
        elif solo_ditto:
            avisos.append(f"{nom_criador} {'es solo macho' if genero == 'macho' else 'no tiene género'}: "
                          f"solo puede criar con Ditto.")

        # 3) Habilidad: se hereda de la madre (o del no-Ditto), misma ranura que en el criador
        hab, ranura_obj = CUALQUIERA, None
        if habilidad:
            habs_p = _habilidades(sesion, p.id)
            if habilidad not in habs_p:
                return error(f"{_nombreForma(sesion, p)} no tiene la habilidad {habilidad}.")
            ranura_obj, oculta = habs_p[habilidad]
            hab = next((n for n, (r, _) in _habilidades(sesion, criador.id).items() if r == ranura_obj), habilidad)
            if hab != habilidad:
                avisos.append(f"{habilidad} corresponde a {hab} en {nom_criador} (misma ranura).")
            avisos.append("Habilidad oculta: 60 % de probabilidad." if oculta else
                          "Habilidad normal: 80 % de probabilidad (misma ranura). Solo cuenta la habilidad del "
                          "progenitor que no es Ditto, o de la madre.")

        def _habContraparte(id_otra):
            if ranura_obj is None:
                return CUALQUIERA
            return next((n for n, (r, _) in _habilidades(sesion, id_otra).items() if r == ranura_obj), CUALQUIERA)

        # 4) Movimientos: solo los de Huevo exclusivos obligan a buscar padre
        luz, huevo, libres = False, set(), []
        if movimientos:
            pool = _movimientos(sesion, {p.id, base.id}, vg)
            vt = sesion.get(NombreMovimiento, ID_PLACAJE_ELECTRICO)
            placaje = vt.nombre if vt else None
            for m in movimientos:
                mets = pool.get(m)
                if placaje and m == placaje and p.id_especie in LINEA_PICHU:
                    luz = True
                elif not mets:
                    return error(f"{m} no se puede aprender en {juego}.")
                elif mets & {NIVEL, MT, TUTOR}:
                    libres.append(m)
                else:
                    huevo.add(m)
            if luz:
                if objeto1 == NINGUNO:
                    objeto1 = BOLALUMINOSA
                else:
                    objeto2 = BOLALUMINOSA
                avisos.append(f"{placaje}: un progenitor debe llevar {BOLALUMINOSA} (no requiere padre donante).")
            if libres:
                avisos.append(f"{', '.join(libres)}: se aprenden después de nacer (nivel/MT/tutor).")

        # 5) Parejas
        region_linea = _regionObjetivo(p)
        ditto = "Ditto"
        parejas, compatibles = [], []

        if p.id_especie == ID_PHIONE:
            parejas.append(_pareja("Crianza con Ditto",
                                   _ficha("Phione o Manaphy", SIN_GENERO, hab),
                                   _ficha(ditto, SIN_GENERO)))

        elif not huevo:
            parejas.append(_pareja("Crianza con Ditto",
                                   _ficha(nom_criador, g1, hab, objeto=objeto1),
                                   _ficha(ditto, SIN_GENERO, objeto=objeto2)))
            if base.id_especie in CONTRAPARTES:
                id_otra = CONTRAPARTES[base.id_especie]
                otra = sesion.get(Especie, id_otra).nombre
                hab_contra = _habContraparte(id_otra)
                parejas.append(_pareja("Contraparte 50 %", _ficha(otra, HEMBRA, hab_contra),
                                       _ficha(f"{ditto} o macho compatible", CUALQUIERA),
                                       [f"Cada huevo de {otra} nace como {nom_base} con 50 % de probabilidad."]))
            if not solo_ditto:
                compatibles = _compatibles(sesion, grupos, vg)

        else:
            # Madres posibles. Cada una puede aportar movimientos; el padre aporta los que falten.
            if solo_ditto and base.id_especie in CONTRAPARTES:
                id_otra = CONTRAPARTES[base.id_especie]
                madre_nom = sesion.get(Especie, id_otra).nombre
                madres = [{"nombre": madre_nom, "grupos": _grupos(sesion, id_otra), "hab": _habContraparte(id_otra),
                           "obj": NINGUNO, "movs": {}, "es_criador": True}]
                metodo = "Contraparte 50 %"
                extra = f"Cada huevo de {madre_nom} nace como {nom_base} con 50 % de probabilidad."
            elif solo_ditto:
                madre_nom, madres, metodo, extra = None, [], "", ""
            else:
                madre_nom, metodo, extra, madres = nom_criador, "Crianza tradicional", "", []
                for m in _madres(sesion, criador, region_linea, huevo, vg):
                    forma = m["forma"]
                    es_criador = forma.id == criador.id
                    hab_m = hab if es_criador else _habContraparte(forma.id)
                    if not es_criador and not m["movs"]:
                        continue                  # no aporta nada: sería la misma pareja repetida
                    if ranura_obj is not None and hab_m == CUALQUIERA:
                        continue                  # esa etapa no tiene la ranura de habilidad pedida
                    madres.append({"nombre": nom_criador if es_criador else _nombreForma(sesion, forma),
                                   "grupos": m["grupos"], "hab": hab_m, "obj": objeto1,
                                   "movs": m["movs"], "es_criador": es_criador})

            # Padres que conocen movimientos (una consulta por cada conjunto distinto de Grupos Huevo)
            linea_obj = _lineaEvolutiva(base.id_especie) | _lineaEvolutiva(criador.id_especie)
            donantes = {}
            for m in madres:
                clave = frozenset(m["grupos"])
                if clave not in donantes:
                    donantes[clave] = _padres(sesion, list(clave), huevo, vg, linea_obj)
            cands = next((donantes[frozenset(m["grupos"])] for m in madres if m["es_criador"]), [])

            # Combinaciones: lo que la madre ya sabe + lo que aporta el padre cubre todos los movimientos huevo
            opciones = []
            for m in madres:
                faltan = huevo - m["movs"].keys()
                costo_madre = _costo({"movs": m["movs"]}, m["movs"])
                if not faltan:                    # la madre sola basta: el otro progenitor es Ditto
                    opciones.append((costo_madre, not m["es_criador"], m["nombre"], "", m, None, faltan))
                    continue
                for c in donantes[frozenset(m["grupos"])]:
                    if faltan <= c["movs"].keys():
                        opciones.append((costo_madre + _costo(c, faltan), not m["es_criador"],
                                         m["nombre"], c["nombre"], m, c, faltan))

            for _, _, _, _, m, c, faltan in sorted(opciones, key=lambda o: o[:4])[:limite]:
                notas = [f"{mov}: {m['nombre']} lo aprende por {NOMBRE_METODO[min(m['movs'][mov], key=RANGO.get)]}."
                         for mov in sorted(m["movs"])]
                if c:
                    notas += [f"{mov}: {c['nombre']} lo aprende por {NOMBRE_METODO[min(c['movs'][mov], key=RANGO.get)]}."
                              for mov in sorted(faltan)]
                    padre = _ficha(c["nombre"], MACHO, movs=sorted(faltan), objeto=objeto2)
                    tipo = metodo
                else:
                    padre = _ficha(ditto, SIN_GENERO, objeto=objeto2)
                    tipo = "Crianza con Ditto"
                if extra:
                    notas.append(extra)
                parejas.append(_pareja(tipo, _ficha(m["nombre"], HEMBRA, m["hab"], sorted(m["movs"]), m["obj"]),
                                       padre, notas))

            # Cadena de 2 pasos si ningún macho sabe todo
            if not parejas and madre_nom and not solo_ditto:
                top = sorted(cands, key=lambda c: (-len(c["movs"]), c["nombre"]))[:60]
                cadenas = []
                for i, a in enumerate(top):
                    for b in top[i + 1:]:
                        if huevo <= a["movs"].keys() | b["movs"].keys():
                            fin, pre = sorted((a, b), key=lambda c: -len(huevo & c["movs"].keys()))
                            m_fin = huevo & fin["movs"].keys()
                            cadenas.append((_costo(fin, m_fin) + _costo(pre, huevo - m_fin), fin, pre, m_fin))
                for _, fin, pre, m_fin in sorted(cadenas, key=lambda t: (t[0], t[1]["nombre"], t[2]["nombre"]))[:limite]:
                    m_pre = huevo - m_fin
                    parejas.append(_pareja(
                        "Cadena de 2 pasos",
                        _ficha(nom_criador, HEMBRA, hab, sorted(m_pre), objeto1),
                        _ficha(fin["nombre"], MACHO, movs=sorted(m_fin), objeto=objeto2),
                        [f"Paso previo: cría {nom_criador} ♀ con {pre['nombre']} ♂ (con {', '.join(sorted(m_pre))}) "
                         f"hasta obtener una hembra; esa hembra es el Progenitor 1."]))
                if parejas:
                    avisos.append("Ningún macho sabe todos los movimientos: hace falta crianza en cadena.")

            # Solo macho / sin género: Ditto solo conserva movimientos que el ejemplar ya tiene
            if solo_ditto:
                if base.id_especie in CONTRAPARTES:
                    avisos.append("Ditto no transmite movimientos nuevos: la opción con Ditto solo sirve si tu ejemplar ya los conoce.")
                else:
                    avisos.append("Ditto no transmite movimientos nuevos y no hay hembras de esta especie.")
                parejas.append(_pareja("Replicar con Ditto",
                                       _ficha(nom_criador, g1, hab, sorted(huevo), objeto1),
                                       _ficha(ditto, SIN_GENERO, objeto=objeto2),
                                       ["Solo sirve si tu ejemplar ya conoce esos movimientos."]))

        if not parejas:
            return error("No se encontró ninguna pareja para esos movimientos.")
        return {"pokemon": _nombreForma(sesion, p), "error": None, "avisos": avisos,
                "parejas": parejas, "compatibles": compatibles}
    finally:
        sesion.close()