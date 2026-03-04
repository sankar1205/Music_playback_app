#routes/albums.py

from fastapi import APIRouter, Depends, HTTPException
from typing import List
import logging

from app.schemas import (CreateAlbum, AlbumResponse, SongResponse)
from app.crud import (insert_data, get_data, delete_data)
from app.dependencies import get_current_user
from app.database import supabase

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/album',tags=['album'])

@router.get('/',response_model=List[AlbumResponse])
def get_all_albums(user=Depends(get_current_user)):
    try:
        albums = get_data('albums', match={'user_id':user.id})
        #print('albums: \n',albums)
        if not albums:
            return []
        
        all_likes = get_data('likes',match={'entity_type':'album'})
        like_count = {}
        for i in all_likes:
            like_count[i['entity_id']] = like_count.get(i['entity_id'],0)+1
        for i in albums:
            i['like_count'] = like_count.get(i['album_id'],0)

        return albums
    except HTTPException:
        raise
    except Exception as e:
        raise Exception(f'albums not found: {str(e)}')
    
@router.post('/create_album')
def create_album(album: CreateAlbum, user=Depends(get_current_user)):
    data = {
        'album_name' : album.album_name,
        'user_id' : user.id
    }
    try:
        response = insert_data('albums',data)
        logger.info(f'Album created successfully: {response}')
    except Exception as e:
        logger.error(f'Album creation failed: {str(e)}')
        raise HTTPException(status_code=500, detail='Album was not created')
    
@router.get('/{album_id}', response_model=List[SongResponse])
async def get_album_songs(album_id:int, user=Depends(get_current_user)):
    try:
        #print(user.id)
        album = get_data('albums', match={'album_id': album_id})
        if not album:
            return []
        songs = get_data('songs',match={'album_id':album_id})

        all_likes = get_data('likes',match={'entity_type':'song'})
        song_likes = {}
        for i in all_likes:
            song_likes[i['entity_id']] = song_likes.get(i['entity_id'],0)+1
        for i in songs:
            i['like_count'] = song_likes.get(i['song_id'],0)
        logger.info(f'fetched the songs from album: {album_id}')
        if not songs:
            logger.error('album not found')
            return []
        return songs
    except HTTPException:
        raise
    except Exception as e:
        raise Exception(f'Album not found: {str(e)}')
    
@router.delete('/{album_id}')
def delete_album(album_id: int, user=Depends(get_current_user)):
    try:
        album = get_data('albums', match={'album_id': album_id, 'user_id':user.id})
        if not album:
            raise HTTPException(status_code=404, detail='Album not found')
        
        album = album[0]
        if album['user_id'] != user.id:
            raise HTTPException(status_code=403, detail='Not authorized to delete this album')
        
        delete_data('likes',match={'entity_id':album_id,'entity_type':'album'})

        songs = get_data('songs', match={'album_id': album_id})
        
        if songs:
            for song in songs:
                delete_data('likes',match={'entity_type':'song','entity_id':song['song_id']})
            delete_data('songs', match={'album_id': album_id})
            song_paths = [song['song_path'] for song in songs]
            supabase.storage.from_('songs').remove(song_paths)
            logger.info(f"Deleted {len(song_paths)} song files from storage")
        response = delete_data(table='albums',match={'album_id':album_id,'user_id':user.id})
        logger.info(f'{album_id} successfully deleted by user {user.id}: {response}')

    except HTTPException:
        raise HTTPException(status_code=500, detail='Delete failed')
    except Exception as e:
        raise Exception(f'delete failed: {str(e)}')



