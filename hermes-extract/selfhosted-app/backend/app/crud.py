from datetime import datetime
from sqlalchemy.orm import Session
from .models import Asset, AuditLog, Task, User
from .schemas import AssetCreate, AssetUpdate, TaskCreate, TaskUpdate


def audit(db: Session, actor: User, action: str, entity_type: str, entity_id: int | None = None, detail: str | None = None):
    row = AuditLog(actor_email=actor.email, action=action, entity_type=entity_type, entity_id=entity_id, detail=detail)
    db.add(row)
    db.commit()


def create_asset(db: Session, actor: User, data: AssetCreate):
    asset = Asset(**data.model_dump())
    db.add(asset)
    db.commit()
    db.refresh(asset)
    audit(db, actor, "create", "asset", asset.id, asset.name)
    return asset


def update_asset(db: Session, actor: User, asset: Asset, data: AssetUpdate):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(asset, key, value)
    db.commit()
    db.refresh(asset)
    audit(db, actor, "update", "asset", asset.id, asset.name)
    return asset


def delete_asset(db: Session, actor: User, asset: Asset):
    asset_id = asset.id
    name = asset.name
    db.delete(asset)
    db.commit()
    audit(db, actor, "delete", "asset", asset_id, name)


def create_task(db: Session, actor: User, data: TaskCreate):
    task = Task(**data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    audit(db, actor, "create", "task", task.id, task.title)
    return task


def update_task(db: Session, actor: User, task: Task, data: TaskUpdate):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(task, key, value)
    task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(task)
    audit(db, actor, "update", "task", task.id, task.title)
    return task


def delete_task(db: Session, actor: User, task: Task):
    task_id = task.id
    title = task.title
    db.delete(task)
    db.commit()
    audit(db, actor, "delete", "task", task_id, title)
