from pathlib import Path
import os
from db.schema import AudioResponse, AudioSchema
from fastapi import HTTPException, status
import uuid
from datetime import datetime

UPLOAD_DIR = Path("data/audio")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Allowed audio formats
ALLOWED_EXTENSIONS = {".mp3", ".wav", ".ogg", ".m4a", ".flac", ".aac"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

audio_database = {}


async def audio_upload_service(files):
    """
    Upload an audio file
    
    - Accepts: MP3, WAV, OGG, M4A, FLAC, AAC
    - Max size: 50MB
    """
    uploaded_items = []


    for file in files:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # Generate unique filename
        audio_id = str(uuid.uuid4())

        unique_filename = f"{audio_id}{file_ext}"
        file_path = UPLOAD_DIR / unique_filename

        
            # Save file
        try:
            # Read and validate file size
            file_size = 0
            with open(file_path, "wb") as buffer:
                while chunk := await file.read(8192):  # Read in 8KB chunks
                    file_size += len(chunk)
                    if file_size > MAX_FILE_SIZE:
                        # Clean up partial file
                        os.remove(file_path)
                        raise HTTPException(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail=f"File too large. Max size: {MAX_FILE_SIZE / (1024*1024)}MB"
                        )
                    buffer.write(chunk)
        
            await file.close()
            print(audio_id)
            # Store metadata
            metadata = AudioSchema(
                id=audio_id,
                filename=unique_filename,
                original_filename=file.filename,
                file_path=str(file_path),
                file_size=file_size,
                content_type=file.content_type or "audio/mpeg",
                uploaded_at=datetime.now().isoformat()
            )
            
            audio_database[audio_id] = metadata.model_dump()

            uploaded_items.append(metadata)

        except Exception as e:
            # Clean up on error
            if file_path.exists():
                os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error uploading file: {str(e)}"
            )
            
        return AudioResponse(
            status="success",
            message="Audio files uploaded successfully",
            data=uploaded_items
        )
            