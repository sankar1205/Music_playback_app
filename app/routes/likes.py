from fastapi import APIRouter, Depends, HTTPException
from typing import List
import logging

from app.schemas import (LikesResponse,CreateLike)
from app.dependencies import get_current_user
from app.crud import *

router = APIRouter(prefix='/likes',tags=['likes'])

@router.post('/like')
async def like_entity(like:CreateLike, user=Depends(get_current_user)):
    try:
        data = {
            'user_id':user.id,
            'entity_type': like.entity_type,
            'entity_id': like.entity_id
        }
        response = insert_data('likes',data)
        #print('likes:\n',likes)
        return response 
    except HTTPException:
        raise 
    except Exception as e:
        raise Exception(f'like failed: {str(e)}')
    
@router.delete('/unlike')
def unlike_entity(like:CreateLike, user=Depends(get_current_user)):
    try:
        response = delete_data('likes',match={
            'entity_type':like.entity_type,
            'entity_id':like.entity_id,
            'user_id':user.id
            })
        return response
    except HTTPException:
        raise
    except Exception as e:
        raise Exception(f'unlike failed: {str(e)}')
    
