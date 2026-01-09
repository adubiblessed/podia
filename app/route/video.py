# from app.main import app
from fastapi import APIRouter, HTTPException, status

router = APIRouter(
    prefix="/video",
    tags=["Video"]
)


# upload
@router.post("/add/", status_code=status.HTTP_201_CREATED)
def add_video_data():
    return {"hello": "this is for video"}

@router.get("/all/")
def return_all_video_data():
    return {"hello": "this is for video"}


@router.get("/{id}/")
def return_each_video_data(id: str):
    return {"hello": "this is for video",
            "id": id}