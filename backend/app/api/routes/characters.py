from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models import Character
from app.schemas.character import CharacterCreate, CharacterUpdate, CharacterResponse
import uuid

router = APIRouter(prefix="/projects/{project_id}/characters", tags=["characters"])


@router.get("", response_model=list[CharacterResponse])
async def list_characters(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Character).where(Character.project_id == project_id).order_by(Character.created_at)
    )
    return result.scalars().all()


@router.post("", response_model=CharacterResponse, status_code=status.HTTP_201_CREATED)
async def create_character(project_id: str, body: CharacterCreate, db: AsyncSession = Depends(get_db)):
    character = Character(
        id=str(uuid.uuid4()),
        project_id=project_id,
        **body.model_dump(),
    )
    db.add(character)
    await db.flush()
    await db.refresh(character)
    return character


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(project_id: str, character_id: str, db: AsyncSession = Depends(get_db)):
    char = await db.get(Character, character_id)
    if not char or char.project_id != project_id:
        raise HTTPException(status_code=404, detail="Character not found")
    return char


@router.patch("/{character_id}", response_model=CharacterResponse)
async def update_character(
    project_id: str, character_id: str, body: CharacterUpdate, db: AsyncSession = Depends(get_db)
):
    char = await db.get(Character, character_id)
    if not char or char.project_id != project_id:
        raise HTTPException(status_code=404, detail="Character not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(char, field, value)
    await db.flush()
    await db.refresh(char)
    return char


@router.delete("/{character_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_character(project_id: str, character_id: str, db: AsyncSession = Depends(get_db)):
    char = await db.get(Character, character_id)
    if not char or char.project_id != project_id:
        raise HTTPException(status_code=404, detail="Character not found")
    await db.delete(char)
