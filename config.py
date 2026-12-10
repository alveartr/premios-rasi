# config.py

# Colores de la app
PRIMARY_BLUE = "#355C9A"
ACCENT_YELLOW = "#FADD7F"
WHITE = "#FFFFFF"

# CATEGORÍAS (cámbialas aquí por nombres reales)
CATEGORIES = [
    "El(la) más colaborador(a)",
    "El(la) más despistado(a)",
    "El(la) más sexy",
    "El(la) más buena vibra",
    "El(la) más fotogénico(a)",
    "El(la) que siempre está conectado(a)",
    "El(la) más teatral",
    "El(la) más ingenioso(a)",
    "El(la) de mayor calidad humana",
]

CATEGORY_DESCRIPTIONS = [
    "Siempre está listo(a) para ayudar… incluso sin que se lo pidan.",
    "Nunca sabe dónde dejó las cosas.",
    "No lo intenta… simplemente pasa y lo confirma.",
    "La energía que necesitas cuando el día va cuesta arriba.",
    "No es tan agraciado(a) pero siempre sale bien en las fotos.",
    "Nunca suelta el celular, ni para lavarse las manos.",
    "Cada reacción merece un escenario, un reflector y un aplauso.",
    "Siempre encuentra una solución, aunque nadie haya entendido el problema.",
    "Su manera de tratar a los demás hace que trabajar a su lado sea un privilegio.",
]

# CANDIDATOS (cámbialos aquí por nombres reales)
CANDIDATES = [
     "Alejandro Urbina",
     "Carolina Sánchez",
     "Danilo Quintero",
     "Diana Ruiz",
     "Duvan Bacca",
     "Gibson Rodríguez",
     "Harold Rueda",
     "Karen Aguirre",
     "Kevin Vergel",
     "Leydi Durán",
     "Lorena Grimaldo",
     "Mayra Gutiérrez",
     "Mónica Monsalve",
     "Nelson Rosas",
     "Nicol López",
     "Oscar Bayona",
     "Ricardo Alvear",
     "Stella Salinas",
]

# USUARIOS DE AUTENTICACIÓN (22 usuarios normales)
USERS = [
    {"username": "usuario1",  "password": "p123a4"},
    {"username": "usuario2",  "password": "p139b2"},
    {"username": "usuario3",  "password": "p167c8"},
    {"username": "usuario4",  "password": "p191d9"},
    {"username": "usuario5",  "password": "p204e1"},
    {"username": "usuario6",  "password": "p226f7"},
    {"username": "usuario7",  "password": "p248g4"},
    {"username": "usuario8",  "password": "p266h2"},
    {"username": "usuario9",  "password": "p295e9"},
    {"username": "usuario10", "password": "p314b6"},
    {"username": "usuario11", "password": "p338m1"},
    {"username": "usuario12", "password": "p352z5"},
    {"username": "usuario13", "password": "p370r2"},
    {"username": "usuario14", "password": "p399k3"},
    {"username": "usuario15", "password": "p401f5"},
    {"username": "usuario16", "password": "p422d4"},
    {"username": "usuario17", "password": "p444c1"},
    {"username": "usuario18", "password": "p465q9"},
    {"username": "usuario19", "password": "p481t6"},
    {"username": "usuario20", "password": "p505a8"},
    {"username": "usuario21", "password": "p519y3"},
    {"username": "usuario22", "password": "p533n7"},
    {"username": "usuario23", "password": "p550r2"},
    {"username": "usuario24", "password": "p577w8"},
    {"username": "usuario25", "password": "p596j5"},
]

# USUARIO ADMIN PARA VER RESULTADOS DETALLADOS
ADMIN_USER = {
    "username": "us_manager9",
    "password": "*R4s!;L3g3nd$26.",  # contraseña más segura
}

# Cada usuario puede enviar su voto completo máximo 2 veces
# (voto inicial + 1 vez para cambiarlo)
MAX_SUBMISSIONS_PER_USER = 2

# Archivos de datos (JSON plano)
USERS_FILE = "users.json"
VOTES_FILE = "votes.json"

# Reconocimiento entre compañeros
VIRTUES = sorted([
    "Generosidad", "Solidaridad", "Empatía", "Humildad", "Honestidad",
    "Integridad", "Respeto", "Paciencia", "Prudencia", "Amabilidad",
    "Compromiso", "Responsabilidad", "Lealtad", "Disciplina", "Perseverancia",
    "Dedicación", "Proactividad", "Confiabilidad", "Creatividad", "Profesionalismo",
    "Compañerismo", "Optimismo", "Entusiasmo", "Resiliencia", "Adaptabilidad",
    "Serenidad", "Cooperación", "Autenticidad", "Altruismo", "Vocación de servicio",
])
VIRTUES_FILE = "virtues.json"

VOTING_OPEN = True  # True = se puede votar / False = votación cerrada

