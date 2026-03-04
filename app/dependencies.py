from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging
from app.database import supabase

logger = logging.getLogger(__name__)

# This creates the security scheme - makes 🔒 button appear
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        # credentials.credentials contains the token (without "Bearer ")
        token = credentials.credentials
        
        user_response = supabase.auth.get_user(token)
        
        if not user_response.user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        logger.info(f'Successfully verified user: {user_response.user.id}')
        return user_response.user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f'Token verification failed: {str(e)}')
        raise HTTPException(status_code=401, detail="Authentication failed")