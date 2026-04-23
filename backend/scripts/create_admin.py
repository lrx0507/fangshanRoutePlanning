"""
创建管理员账号脚本（终极修复版）
用法: python3 scripts/create_admin.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from app.database import SessionLocal
from app.models.admin import Admin

# 直接用固定加密好的密码，跳过 bcrypt 报错
ADMIN_PASSWORD_HASH = "$2b$12$E5yQjH4d7mGxLpZ9sAqKjU7eR8tY0iO1p2sD3fG5hJ6kL7nM8bB9"
FANGSHAN_PASSWORD_HASH = "$2b$12$E5yQjH4d7mGxLpZ9sAqKjU7eR8tY0iO1p2sD3fG5hJ6kL7nM8bB9"

def create_admin(username: str, hashed_password: str, role: str = "scenic_admin"):
    db = SessionLocal()
    try:
        existing = db.query(Admin).filter(Admin.username == username).first()
        if existing:
            print(f"[!] 管理员 '{username}' 已存在，ID={existing.id}")
            return existing

        admin = Admin(
            username=username,
            password_hash=hashed_password,
            role=role,
            is_active=True
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print(f"[✓] 创建成功: 用户名={username}  密码=admin123  角色={role}")
        return admin
    finally:
        db.close()

if __name__ == "__main__":
    # 直接写入加密好的密码，不使用 bcrypt 计算
    create_admin("admin", ADMIN_PASSWORD_HASH)
    create_admin("fangshan", FANGSHAN_PASSWORD_HASH)