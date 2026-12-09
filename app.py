# app.py

import os
import json
from config import VOTING_OPEN, VIRTUES, VIRTUES_FILE
from collections import Counter
from flask import Flask, render_template, request, redirect, url_for, session, flash

from config import (
    CATEGORIES,
    CATEGORY_DESCRIPTIONS,
    CANDIDATES,
    USERS,
    ADMIN_USER,
    PRIMARY_BLUE,
    ACCENT_YELLOW,
    WHITE,
    MAX_SUBMISSIONS_PER_USER,
    USERS_FILE,
    VOTES_FILE,
)

app = Flask(__name__)
app.secret_key = "cambia_esto_por_algo_secreto_y_largo"


# =========================
# Helpers de archivos JSON
# =========================

def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def init_data_files():
    """
    Inicializa los archivos users.json y votes.json si no existen.
    Crea 20 usuarios normales + 1 admin.
    """
    # Inicializar usuarios.json
    if not os.path.exists(USERS_FILE):
        users_data = {"users": []}
        user_id = 1

        # Usuarios normales
        for u in USERS:
            users_data["users"].append(
                {
                    "id": user_id,
                    "username": u["username"],
                    "password": u["password"],
                    "submissions": 0,
                    "is_admin": False,
                }
            )
            user_id += 1

        # Usuario admin
        users_data["users"].append(
            {
                "id": user_id,
                "username": ADMIN_USER["username"],
                "password": ADMIN_USER["password"],
                "submissions": 0,
                "is_admin": True,
            }
        )

        save_json(USERS_FILE, users_data)

    # Inicializar votes.json
    if not os.path.exists(VOTES_FILE):
        votes_data = {"votes": []}
        save_json(VOTES_FILE, votes_data)


def get_all_users():
    data = load_json(USERS_FILE, {"users": []})
    return data["users"]


def save_all_users(users):
    save_json(USERS_FILE, {"users": users})


def get_all_votes():
    data = load_json(VOTES_FILE, {"votes": []})
    return data["votes"]


def save_all_votes(votes):
    save_json(VOTES_FILE, {"votes": votes})


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    users = get_all_users()
    for u in users:
        if u["id"] == user_id:
            return u
    return None


def is_admin_user(user):
    return bool(
        user and user["username"] == ADMIN_USER["username"]
    )


@app.context_processor
def inject_navigation_context():
    user = get_current_user()

    return {
        "username": user["username"] if user else None,
        "is_admin": is_admin_user(user),
        "voting_open": VOTING_OPEN,
    }


@app.before_request
def validate_access_permissions():
    endpoint = request.endpoint

    admin_endpoints = {
        "admin_results",
        "admin_virtues",
        "admin_presentation",
    }

    protected_endpoints = admin_endpoints | {
        "vote",
        "virtues",
        "nominated",
    }

    if endpoint not in protected_endpoints:
        return None

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    if is_admin_user(user):
        return None

    if endpoint in admin_endpoints:
        flash("Acceso exclusivo para el administrador.", "error")
        return redirect(
            url_for("vote" if VOTING_OPEN else "nominated")
        )

    if endpoint == "nominated" and VOTING_OPEN:
        return redirect(url_for("vote"))

    if endpoint in {"vote", "virtues"} and not VOTING_OPEN:
        return redirect(url_for("nominated"))

    return None

def compute_vote_counts():
    """
    Devuelve un dict:
    counts[category_index] = Counter({candidate_index: votos})
    """
    votes = get_all_votes()
    counts = {
        cat_idx: Counter() for cat_idx in range(len(CATEGORIES))
    }
    for v in votes:
        cat = v["category_index"]
        cand = v["candidate_index"]
        if 0 <= cat < len(CATEGORIES) and 0 <= cand < len(CANDIDATES):
            counts[cat][cand] += 1
    return counts


# ✅ IMPORTANTE: inicializamos los archivos de datos al cargar el módulo
init_data_files()


# ==========
# Rutas
# ==========

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("vote"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        users = get_all_users()
        user = next(
            (u for u in users if u["username"] == username and u["password"] == password),
            None,
        )

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["is_admin"] = is_admin_user(user)
            flash("Inicio de sesión exitoso.", "success")
            if is_admin_user(user) or VOTING_OPEN:
                return redirect(url_for("vote"))

            return redirect(url_for("nominated"))

        else:
            flash("Usuario o contraseña incorrectos.", "error")

    return render_template(
        "login.html",
        primary_blue=PRIMARY_BLUE,
        accent_yellow=ACCENT_YELLOW,
        white=WHITE,
        username=None,
        is_admin=False,
    )


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("login"))


@app.route("/vote", methods=["GET", "POST"])
def vote():
    user = get_current_user()
    if not user:
        flash("Debes iniciar sesión.", "error")
        return redirect(url_for("login"))

    users = get_all_users()
    # refrescar usuario desde lista
    for u in users:
        if u["id"] == user["id"]:
            user = u
            break

    user_id = user["id"]
    submissions = user.get("submissions", 0)

    votes = get_all_votes()

    # Cargar votos actuales del usuario en un dict: {category_index: candidate_index}
    existing_votes = {}
    for v in votes:
        if v["user_id"] == user_id:
            existing_votes[v["category_index"]] = v["candidate_index"]

    if not VOTING_OPEN and request.method == "POST":
        flash(
            "La votación ya está cerrada. Solo puedes ver tu votación registrada.",
            "info"
        )
        return redirect(url_for("vote"))

    if request.method == "POST":
        if submissions >= MAX_SUBMISSIONS_PER_USER:
            flash("Ya has utilizado tu voto y tu cambio. No puedes modificarlo nuevamente.", "error")
            return redirect(url_for("vote"))

        # Validar que todas las categorías tengan selección
        votes_to_save = {}
        for idx in range(len(CATEGORIES)):
            field_name = f"category_{idx}"
            val = request.form.get(field_name)
            if val is None or val == "":
                flash("Debes votar en TODAS las categorías antes de guardar.", "error")
                return redirect(url_for("vote"))
            try:
                candidate_index = int(val)
            except ValueError:
                flash("Ocurrió un error en el formulario. Intenta de nuevo.", "error")
                return redirect(url_for("vote"))

            if candidate_index < 0 or candidate_index >= len(CANDIDATES):
                flash("Candidato inválido en alguna categoría.", "error")
                return redirect(url_for("vote"))

            votes_to_save[idx] = candidate_index

        # Guardar / actualizar votos en memoria
        for cat_idx, cand_idx in votes_to_save.items():
            # Buscar si ya existe un voto para ese user+category
            found = False
            for v in votes:
                if v["user_id"] == user_id and v["category_index"] == cat_idx:
                    v["candidate_index"] = cand_idx
                    found = True
                    break
            if not found:
                votes.append(
                    {
                        "user_id": user_id,
                        "category_index": cat_idx,
                        "candidate_index": cand_idx,
                    }
                )

        # Actualizar submissions del usuario
        for u in users:
            if u["id"] == user_id:
                u["submissions"] = u.get("submissions", 0) + 1
                submissions = u["submissions"]
                break

        save_all_votes(votes)
        save_all_users(users)

        if submissions == 1:
            flash("Voto registrado. Aún podrás cambiarlo UNA vez más.", "success")
        else:
            flash("Tu voto ha sido ACTUALIZADO. Ya no podrás cambiarlo de nuevo.", "success")

        return redirect(url_for("virtues"))

    can_still_edit = submissions < MAX_SUBMISSIONS_PER_USER

    category_data = list(enumerate(CATEGORIES))
    candidates_data = list(enumerate(CANDIDATES))

    return render_template(
        "vote.html",
        has_award_vote=all(i in existing_votes for i in range(len(CATEGORIES))),
        category_data=category_data,
        candidates_data=candidates_data,
        category_desc=CATEGORY_DESCRIPTIONS,
        existing_votes=existing_votes,
        voting_open=VOTING_OPEN,
        can_still_edit=can_still_edit,
        submissions=submissions,
        max_submissions=MAX_SUBMISSIONS_PER_USER,
        primary_blue=PRIMARY_BLUE,
        accent_yellow=ACCENT_YELLOW,
        white=WHITE,
        username=session.get("username"),
        is_admin=is_admin_user(get_current_user()),
    )



@app.route("/virtues", methods=["GET", "POST"])
def virtues():
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))
    user_id = user["id"]
    voted = {v["category_index"] for v in get_all_votes() if v["user_id"] == user_id}
    if not set(range(len(CATEGORIES))).issubset(voted):
        flash("Primero debes votar en todas las categorías.", "info")
        return redirect(url_for("vote"))
    data = load_json(VIRTUES_FILE, {"ballots": {}})
    ballots = data["ballots"]
    key = str(user_id)
    previous = ballots.get(key, {})
    submissions = previous.get("submissions", 0)
    editable = VOTING_OPEN and submissions < MAX_SUBMISSIONS_PER_USER
    if request.method == "POST":
        if not editable:
            flash("No puedes modificar este reconocimiento.", "error")
            return redirect(url_for("virtues"))
        selections = {}
        for i, name in enumerate(CANDIDATES):
            values = [request.form.get(f"virtue_{i}_{j}", "") for j in (1, 2)]
            chosen = [v for v in values if v]
            if any(v not in VIRTUES for v in chosen) or len(chosen) != len(set(chosen)):
                flash("Selecciona virtudes válidas y diferentes para cada persona.", "error")
                return redirect(url_for("virtues"))
            selections[name] = chosen
        ballots[key] = {"submissions": submissions + 1, "selections": selections}
        save_json(VIRTUES_FILE, data)
        flash("Reconocimiento guardado correctamente.", "success")
        return redirect(url_for("virtues"))
    return render_template("virtues.html", candidates=list(enumerate(CANDIDATES)),
        virtues=VIRTUES, selections=previous.get("selections", {}), editable=editable,
        submissions=submissions, max_submissions=MAX_SUBMISSIONS_PER_USER,
        voting_open=VOTING_OPEN, primary_blue=PRIMARY_BLUE, accent_yellow=ACCENT_YELLOW,
        white=WHITE, username=user["username"], is_admin=is_admin_user(user))


@app.route("/admin/virtues")
def admin_virtues():
    user = get_current_user()
    if not user or not is_admin_user(user):
        return redirect(url_for("vote"))
    ballots = load_json(VIRTUES_FILE, {"ballots": {}})["ballots"]
    counts = {name: Counter() for name in CANDIDATES}
    for ballot in ballots.values():
        for name, chosen in ballot.get("selections", {}).items():
            if name in counts:
                counts[name].update(set(chosen).intersection(VIRTUES))
    rows = []
    for name, counter in counts.items():
        ranked = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
        tie = len(ranked) > 2 and ranked[1][1] == ranked[2][1]
        rows.append((name, ranked, tie))
    return render_template("admin_virtues.html", rows=rows, total=len(ballots),
        voting_open=VOTING_OPEN, primary_blue=PRIMARY_BLUE, accent_yellow=ACCENT_YELLOW,
        white=WHITE, username=user["username"], is_admin=True)


@app.route("/nominated")
def nominated():
    """
    Vista para TODOS los usuarios: muestra solo los NOMINADOS (top 5 por categoría),
    ordenados alfabéticamente, sin cantidades de votos.
    """
    user = get_current_user()
    if not user:
        flash("Debes iniciar sesión.", "error")
        return redirect(url_for("login"))

    counts = compute_vote_counts()

    # nominated_data[cat_idx] = [lista de nombres nominados]
    nominated_data = {}
    for cat_idx in range(len(CATEGORIES)):
        counter = counts[cat_idx]  # Counter({candidate_index: votos})

        # Lista de (candidate_index, votos) ordenada desc por votos, luego por nombre
        items = sorted(
            counter.items(),
            key=lambda x: (-x[1], CANDIDATES[x[0]].lower())
        )

        top_indices = [cand_idx for cand_idx, _ in items[:5]]
        top_names = [CANDIDATES[i] for i in top_indices]

        # Orden alfabético por nombre
        top_names_sorted = sorted(top_names, key=lambda s: s.lower())

        nominated_data[cat_idx] = top_names_sorted

    category_data = list(enumerate(CATEGORIES))

    return render_template(
        "nominated.html",
        category_data=category_data,
        nominated_data=nominated_data,
        primary_blue=PRIMARY_BLUE,
        accent_yellow=ACCENT_YELLOW,
        white=WHITE,
        username=session.get("username"),
        is_admin=is_admin_user(get_current_user()),
    )


@app.route("/admin/results", methods=["GET", "POST"])
def admin_results():
    """
    Vista solo para ADMIN:
    - Selecciona categoría
    - Ve todos los candidatos con cantidad de votos, ordenados de mayor a menor
    """
    user = get_current_user()
    if not user:
        flash("Debes iniciar sesión.", "error")
        return redirect(url_for("login"))

    selected_category_index = 0
    if request.method == "POST":
        cat_str = request.form.get("category_index", "0")
        try:
            selected_category_index = int(cat_str)
        except ValueError:
            selected_category_index = 0

    if selected_category_index < 0 or selected_category_index >= len(CATEGORIES):
        selected_category_index = 0

    counts = compute_vote_counts()
    counter = counts[selected_category_index]

    # Construimos lista (nombre_candidato, votos) para TODOS los candidatos,
    # incluyendo los que tienen 0 votos
    results_list = []
    for cand_idx, cand_name in enumerate(CANDIDATES):
        votes = counter.get(cand_idx, 0)
        results_list.append((cand_name, votes))

    # Ordenar desc por votos, luego alfabéticamente
    results_list.sort(key=lambda x: (-x[1], x[0].lower()))

    category_data = list(enumerate(CATEGORIES))

    return render_template(
        "admin_results.html",
        category_data=category_data,
        selected_category_index=selected_category_index,
        results_list=results_list,
        primary_blue=PRIMARY_BLUE,
        accent_yellow=ACCENT_YELLOW,
        white=WHITE,
        username=session.get("username"),
        is_admin=True,
    )

@app.route("/admin/presentation", methods=["GET", "POST"])
def admin_presentation():
    user = get_current_user()
    if not user or not is_admin_user(user):
        flash("Acceso solo para administrador.", "error")
        return redirect(url_for("login"))

    # categoría seleccionada
    try:
        selected_category_index = int(request.values.get("category_index", "0"))
    except ValueError:
        selected_category_index = 0

    if selected_category_index < 0 or selected_category_index >= len(CATEGORIES):
        selected_category_index = 0

    # etapa de revelación: nominees -> second -> first
    stage = request.values.get("stage", "nominees")
    if stage not in ("nominees", "second", "first"):
        stage = "nominees"

    counts = compute_vote_counts()
    counter = counts[selected_category_index]

    # Lista de candidatos con votos (incluye 0), ordenada por votos desc y nombre asc
    ordered = []
    for i, name in enumerate(CANDIDATES):
        ordered.append((i, counter.get(i, 0), name))
    ordered.sort(key=lambda x: (-x[1], x[2].lower()))

    # 5 nominados = top 5 por votación (con desempate por nombre), pero mostrados alfabéticamente
    top5 = ordered[:5]
    nominees_names = sorted([x[2] for x in top5], key=lambda s: s.lower())

    # Calcular 1er y 2do lugar (con empates)
    max_votes = max([v for _, v, _ in ordered], default=0)
    first_place = []
    first_votes = 0
    if max_votes > 0:
        first_votes = max_votes
        first_place = [(name, votes) for _, votes, name in ordered if votes == max_votes]

    # Segundo lugar = siguiente cantidad distinta menor a max_votes
    second_votes = None
    for _, votes, _name in ordered:
        if votes < max_votes:
            second_votes = votes
            break

    second_place = []
    if second_votes is not None and second_votes > 0:
        second_place = [(name, votes) for _, votes, name in ordered if votes == second_votes]

    category_data = list(enumerate(CATEGORIES))

    return render_template(
        "admin_presentation.html",
        category_data=category_data,
        selected_category_index=selected_category_index,
        nominees_names=nominees_names,
        stage=stage,
        first_place=first_place,     # lista [(nombre, votos), ...]
        second_place=second_place,   # lista [(nombre, votos), ...]
        primary_blue=PRIMARY_BLUE,
        accent_yellow=ACCENT_YELLOW,
        white=WHITE,
        username=session.get("username"),
        is_admin=True,
    )

if __name__ == "__main__":
    # En Mac o VPS puedes usar esto directamente
    app.run(host="0.0.0.0", port=5001, debug=False)

