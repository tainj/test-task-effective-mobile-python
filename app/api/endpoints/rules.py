from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.database import get_db
from app.models import AccessRoleRule, BusinessElement, Role, User
from app.schemas.rule import AccessRuleCreate, AccessRuleResponse, AccessRuleUpdate

router = APIRouter(prefix="/api/admin/rules", tags=["RBAC Rules"])


def _get_rule_or_404(db: Session, rule_id: int) -> AccessRoleRule:
    rule = db.query(AccessRoleRule).filter(AccessRoleRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")
    return rule


@router.get("", response_model=list[AccessRuleResponse])
def list_rules(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return db.query(AccessRoleRule).order_by(AccessRoleRule.id.asc()).all()


@router.post("", response_model=AccessRuleResponse, status_code=status.HTTP_201_CREATED)
def create_rule(
    payload: AccessRuleCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    role = db.query(Role).filter(Role.id == payload.role_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role not found")

    element = db.query(BusinessElement).filter(BusinessElement.id == payload.element_id).first()
    if not element:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Business element not found")

    rule = AccessRoleRule(**payload.model_dump())
    db.add(rule)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rule for this role and element already exists")
    db.refresh(rule)
    return rule


@router.put("/{rule_id}", response_model=AccessRuleResponse)
def update_rule(
    rule_id: int,
    payload: AccessRuleUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    rule = _get_rule_or_404(db, rule_id)

    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(rule, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to update rule")
    db.refresh(rule)
    return rule


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    rule = _get_rule_or_404(db, rule_id)
    db.delete(rule)
    db.commit()
    return None


@router.post("/users/{user_id}/role", status_code=status.HTTP_200_OK)
def assign_role_to_user(
    user_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

    user.role_id = role_id
    db.commit()
    db.refresh(user)
    return {"message": "Role assigned successfully", "user_id": user.id, "role_id": role.id}
