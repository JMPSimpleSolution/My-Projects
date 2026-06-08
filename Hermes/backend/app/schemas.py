from datetime import datetime
from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AssetBase(BaseModel):
    name: str
    category: str = "general"
    hostname: str | None = None
    ip_address: str | None = None
    location: str | None = None
    status: str = "active"
    notes: str | None = None


class AssetCreate(AssetBase):
    pass


class AssetUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    hostname: str | None = None
    ip_address: str | None = None
    location: str | None = None
    status: str | None = None
    notes: str | None = None


class AssetOut(AssetBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TaskBase(BaseModel):
    title: str
    description: str | None = None
    status: str = "open"
    priority: str = "medium"
    asset_id: int | None = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    priority: str | None = None
    asset_id: int | None = None


class TaskOut(TaskBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AuditLogOut(BaseModel):
    id: int
    actor_email: str
    action: str
    entity_type: str
    entity_id: int | None
    detail: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardOut(BaseModel):
    asset_count: int
    active_asset_count: int
    open_task_count: int
    high_priority_task_count: int
