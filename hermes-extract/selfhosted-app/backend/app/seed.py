from .auth import hash_password
from .database import Base, SessionLocal, engine
from .models import Asset, Task, User


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "admin@example.com").first():
            db.add(User(email="admin@example.com", hashed_password=hash_password("ChangeMe123!"), is_admin=True))
        if db.query(Asset).count() == 0:
            db.add_all([
                Asset(name="Primary Server", category="server", hostname="selfhost-01", ip_address="192.168.1.10", location="home rack"),
                Asset(name="Edge Router", category="network", hostname="router", ip_address="192.168.1.1", location="network closet"),
            ])
        if db.query(Task).count() == 0:
            db.add_all([
                Task(title="Rotate default admin password", priority="high"),
                Task(title="Configure nightly database backup", priority="high"),
            ])
        db.commit()
        print("Seed complete")
    finally:
        db.close()


if __name__ == "__main__":
    main()
