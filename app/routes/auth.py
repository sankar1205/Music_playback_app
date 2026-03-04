#routes/auth.py

from fastapi import APIRouter, HTTPException
import logging 

from app.database import supabase
from app.schemas import (UserRegister, UserLogin)

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/auth', tags=['auth'])

@router.post('/signup')
def signup(user: UserRegister):
    try:
        email=user.email.strip().lower()
        response = supabase.auth.sign_up({
            'email': email,
            'password': user.password,
            'options': {
                'data': {'display_name':user.username}
            }
        })
        if response.user is None:
            raise HTTPException(status_code=400, detail="Registration failed")
            
        logger.info(f'{email} successfully signed up')
        return {
            'user_id':response.user.id,
            'email':response.user.email
        }
    except Exception as e:
        logger.error(f'Sign up failed for {email}: {str(e)} ')
        raise HTTPException(status_code=400, detail=f'Sign up failed: {str(e)}')
    
@router.post('/signin')
def signin(user: UserLogin):
    try:
        response = supabase.auth.sign_in_with_password({
            'email':user.email,
            'password':user.password
        })
        logger.info(f'{user.email} successfully signed in')
        return {
            'access_token':response.session.access_token,
            'refresh_token':response.session.refresh_token
        }
    except Exception as e:
        logger.error(f'{user.email} failed to signin: {str(e)}')
        raise HTTPException(status_code=401, detail='Invalid email or password')

@router.post('/signout')
def signout():
    try:
        supabase.auth.sign_out()
        logger.info("User signed out")
        return {'message':'User signed out successfully'}
    except Exception as e:
        logger.error(f"Sign out failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Sign out failed")