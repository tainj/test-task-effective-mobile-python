from pydantic import BaseModel
from typing import Optional


class AccessRuleBase(BaseModel):
    role_id: int
    element_id: int
    read_permission: bool = False
    read_all_permission: bool = False
    create_permission: bool = False
    update_permission: bool = False
    update_all_permission: bool = False
    delete_permission: bool = False
    delete_all_permission: bool = False


class AccessRuleCreate(AccessRuleBase):
    pass


class AccessRuleUpdate(BaseModel):
    read_permission: Optional[bool]
    read_all_permission: Optional[bool]
    create_permission: Optional[bool]
    update_permission: Optional[bool]
    update_all_permission: Optional[bool]
    delete_permission: Optional[bool]
    delete_all_permission: Optional[bool]


class AccessRuleResponse(AccessRuleBase):
    id: int

    class Config:
        orm_mode = True
