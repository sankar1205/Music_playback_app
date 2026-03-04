from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from app.database import supabase
import logging


from app.schemas import (SongResponse)
from app.dependencies import get_current_user
from app.crud import (get_data, insert_data, delete_data)

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/songs',tags=['songs'])

@router.post('/upload')
async def upload_song(
    song_name: str = Form(...),
    album_id: int = Form(...),
    duration: int = Form(None),
    file: UploadFile = File(...),
    user=Depends(get_current_user)):
    try:
        album = get_data('albums',match={'album_id':album_id,'user_id':user.id})
        if not album:
            raise HTTPException(status_code=404, detail='Album not found')
        
        allowed_types = ['audio/mpeg', 'audio/wav', 'audio/mp3', 'audio/ogg']
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail='Invalid file type. Only audio files allowed.')
        
        if '.' in song_name:
            song_name = song_name.split('.')[0]
        file_extn = file.filename.split('.')[-1]

        import uuid
        unique_id = str(uuid.uuid4())[:8]
        safe_filename = f'{unique_id}_{song_name}.{file_extn}'
        file_path = f'{user.id}/album_{album_id}/{safe_filename}'

        file_content = await file.read()
        supabase.storage.from_('songs').upload(
            path=file_path, 
            file=file_content, 
            file_options={'content-type':file.content_type}
        )

        song_url = supabase.storage.from_('songs').get_public_url(file_path)
        
        song_data = {
            'song_name' : song_name,
            'album_id' : album_id,
            'duration' : duration,
            'song_url' : song_url,
            'song_path' : file_path
        }

        response = insert_data(table='songs', data=song_data)
        logger.info(f'Song successfully uploaded: {response}')
        return response[0]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f'Upload failed: {str(e)}')
        raise HTTPException(status_code=500, detail='Upload failed')
    
@router.get('/{song_id}', response_model=SongResponse)
async def get_song(song_id: int, user=Depends(get_current_user)):
    try:
        song = get_data('songs',match={'song_id':song_id})
        if not song:
            raise HTTPException(status_code=404, detail='song not found')
        song = song[0]
        likes = get_data('likes',match={'entity_id':song_id, 'entity_type':'song'})
        song['like_count'] = len(likes)
        print(f'song {type(song)}:\n',song)
        logger.info(f'{song_id} successfully fetched')

        return song
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500,detail=f'Song was not fetched: {str(e)}')
    
@router.delete('/{song_id}')
async def delete_song(song_id:int, user=Depends(get_current_user)):
    try:
        song = get_data('songs',match={'song_id':song_id})
        if not song:
            raise HTTPException(status_code=404, detail='song not found')
        song=song[0]

        delete_data('likes',match={
            'entity_type':'song',
            'entity_id':song_id
            })

        album = get_data('albums',match={'album_id':song['album_id']})
        if not album or album[0]['user_id']!=user.id:
            raise HTTPException(status_code=403,detail='Not authorized to delete this song')
        supabase.storage.from_('songs').remove([song['song_path']])
        response = delete_data('songs',match={'song_id':song_id})
        logger.info(f'song {song_id} deleted successfully')
        return response[0]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f'Deletion failed for song {song_id}: {str(e)}')
        raise HTTPException(status_code=500, detail='Deletion failed for song: {song_id}')
    

        