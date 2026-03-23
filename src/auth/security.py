# Datos de usuarios (en producción esto iría en una base de datos)
# Esto es provicional para la versión 0.0.2 del modelo de POS.

USUARIOS = {
    "admin": {
        "password": "admin",
        "nombre": "Administrador Principal",
        "rol": "admin",
        "email": "admin@sistema.com"
    },
    "vendedor": {
        "password": "vendedor123", 
        "nombre": "Vendedor Principal",
        "rol": "vendedor",
        "email": "vendedor@sistema.com"
    }
}

def authenticate_user(username, password):
    if username in USUARIOS and USUARIOS[username]["password"] == password:
        return {
            "username": username,
            "nombre": USUARIOS[username]["nombre"],
            "rol": USUARIOS[username]["rol"],
            "email": USUARIOS[username]["email"]
        }
    return None