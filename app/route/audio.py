from fastapi import APIRouter, status,  UploadFile, File, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from db.schema import AudioResponse, AudioSchema
from service.audio_service import audio_upload_service, audio_database
from pathlib import Path
import os


router = APIRouter(
    prefix="/audio",
    tags=["Audio"]
)


@router.post("/upload/", response_model=AudioResponse, status_code=status.HTTP_201_CREATED)
async def upload_audio(files:list[UploadFile]  = File(...)):
    service = await audio_upload_service(files)
    print(service)

    return service


@router.get("/list")
def list_all_audio():
    """Get list of all uploaded audio files"""
    return {
        "status": "success",
        "count": len(audio_database),
        "data": list(audio_database.values())
    }

@router.get("/{audio_id}/stream")
def stream_audio(audio_id: str):
    """Stream audio file"""
    if audio_id not in audio_database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audio with id '{audio_id}' not found"
        )
    
    audio_info = audio_database[audio_id]
    file_path = Path(audio_info["file_path"])
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audio file not found on server"
        )
    
    def loadfile():
        with open(file_path, mode="rb") as file_like:
            yield from file_like
    
    return StreamingResponse(
        loadfile(),
        media_type=audio_info["content_type"],
        headers={
            "Content-Disposition": f'inline; filename="{audio_info["original_filename"]}"'
        }
    )


# --- Delete Audio ---
@router.delete("/{audio_id}/")
def delete_audio(audio_id: str):
    """Delete an audio file"""
    if audio_id not in audio_database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audio with id '{audio_id}' not found"
        )
    
    audio_info = audio_database[audio_id]
    file_path = Path(audio_info["file_path"])
    
    # Delete file from disk
    if file_path.exists():
        os.remove(file_path)
    
    # Remove from database
    del audio_database[audio_id]
    
    return {
        "status": "success",
        "message": "Audio deleted successfully"
    }

# --- Download Audio ---
@router.get("/{audio_id}/download")
def download_audio(audio_id: str):
    """Download audio file"""
    if audio_id not in audio_database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audio with id '{audio_id}' not found"
        )
    
    audio_info = audio_database[audio_id]
    file_path = Path(audio_info["file_path"])
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audio file not found on server"
        )
    
    return FileResponse(
        path=file_path,
        media_type=audio_info["content_type"],
        filename=audio_info["original_filename"]
    )

@router.get("/{id}/")
async def return_each_audio_data(id: str):
    return {"hello": "this is for video",
            "id": id}