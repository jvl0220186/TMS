from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth import verify_token
from storage import JSONStorage

security = HTTPBearer()
storage = JSONStorage()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Obtener usuario actual desde token"""
    token = credentials.credentials
    payload = verify_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )
    
    usuario = storage.get_by_id("usuarios", payload["user_id"])
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    return {
        "id": usuario["id"],
        "usuario": usuario.get("usuario", usuario.get("nombre", "")),
        "nombre": usuario["nombre"],
        "rol": usuario["rol"],
        "permisos": usuario.get("permisos", [])
    }
