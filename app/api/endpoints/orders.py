from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas.order import OrderCreate, OrderResponse, OrderUpdate
from app.services.authorization import AuthorizationService
from app.services.mock_resources import MockResourceService

router = APIRouter(prefix="/api/orders", tags=["Mock Orders"])


@router.get("", response_model=list[OrderResponse])
def list_orders(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    authz = AuthorizationService(db)
    rule = authz.get_rule(current_user, "orders")
    if not rule or not (rule.read_permission or rule.read_all_permission):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return service.list_resources(current_user, "orders")


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    try:
        record = service.create_resource(current_user, "orders", payload.model_dump())
    except PermissionError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return record


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    record = service.get_resource(current_user, "orders", order_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return record


@router.put("/{order_id}", response_model=OrderResponse)
def update_order(order_id: int, payload: OrderUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    record = service.update_resource(current_user, "orders", order_id, payload.model_dump(exclude_unset=True))
    if not record:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return record


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MockResourceService(db)
    deleted = service.delete_resource(current_user, "orders", order_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    return None
