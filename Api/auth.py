from datetime import datetime, timedelta
from typing import Optional, Dict
import jwt
import os

SECRET_KEY = os.getenv("SECRET_KEY", "tms_secret_key_change_in_production")
ALGORITHM = "HS256"

def create_token(user_id: int, rol: str) -> str:
    """Crear token JWT"""
    payload = {
        "user_id": user_id,
        "rol": rol,
        "exp": datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str) -> Optional[Dict]:
    """Verificar y decodificar token JWT"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
