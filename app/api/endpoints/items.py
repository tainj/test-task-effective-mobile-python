from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas.item import ItemCreate, ItemResponse, ItemUpdate
from app.services.authorization import AuthorizationService
from app.services.mock_resources import MockResourceService

router = APIRouter(prefix="/api/items", tags=["Mock Items"])


@router.get("", response_model=list[ItemResponse])
def list_items(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    authz = AuthorizationService(db)
    rule = authz.get_rule(current_user, "items")
    if not rule or not (rule.read_permission or rule.read_all_permission):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return service.list_resources(current_user, "items")


@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    try:
        record = service.create_resource(current_user, "items", payload.model_dump())
    except PermissionError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return record


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    record = service.get_resource(current_user, "items", item_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return record


@router.put("/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, payload: ItemUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    record = service.update_resource(current_user, "items", item_id, payload.model_dump(exclude_unset=True))
    if not record:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return record


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    deleted = service.delete_resource(current_user, "items", item_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return None
