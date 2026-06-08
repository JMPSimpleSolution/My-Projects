from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .auth import authenticate_user, create_access_token, get_current_user
from .config import settings
from .crud import create_asset, create_task, delete_asset, delete_task, update_asset, update_task
from .database import Base, engine, get_db
from .models import Asset, AuditLog, Task, User
from .schemas import AssetCreate, AssetOut, AssetUpdate, AuditLogOut, DashboardOut, LoginRequest, TaskCreate, TaskOut, TaskUpdate, Token, UserOut

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/auth/login", response_model=Token)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return Token(access_token=create_access_token(user.email))


@app.get("/api/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@app.get("/api/dashboard", response_model=DashboardOut)
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return DashboardOut(
        asset_count=db.query(Asset).count(),
        active_asset_count=db.query(Asset).filter(Asset.status == "active").count(),
        open_task_count=db.query(Task).filter(Task.status == "open").count(),
        high_priority_task_count=db.query(Task).filter(Task.priority == "high").count(),
    )


@app.get("/api/assets", response_model=list[AssetOut])
def list_assets(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Asset).order_by(Asset.created_at.desc()).all()


@app.post("/api/assets", response_model=AssetOut)
def add_asset(payload: AssetCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return create_asset(db, user, payload)


@app.patch("/api/assets/{asset_id}", response_model=AssetOut)
def patch_asset(asset_id: int, payload: AssetUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    asset = db.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return update_asset(db, user, asset, payload)


@app.delete("/api/assets/{asset_id}")
def remove_asset(asset_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    asset = db.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    delete_asset(db, user, asset)
    return {"status": "deleted"}


@app.get("/api/tasks", response_model=list[TaskOut])
def list_tasks(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Task).order_by(Task.created_at.desc()).all()


@app.post("/api/tasks", response_model=TaskOut)
def add_task(payload: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return create_task(db, user, payload)


@app.patch("/api/tasks/{task_id}", response_model=TaskOut)
def patch_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return update_task(db, user, task, payload)


@app.delete("/api/tasks/{task_id}")
def remove_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    delete_task(db, user, task)
    return {"status": "deleted"}


@app.get("/api/audit", response_model=list[AuditLogOut])
def list_audit(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
