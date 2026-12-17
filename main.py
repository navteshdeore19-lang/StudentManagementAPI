from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, EmailStr, field_validator, ConfigDict
from pwdlib import PasswordHash
import jwt
from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
import os
from dotenv import load_dotenv
from database import engine, Base, SessionLocal
import models
from contextlib import asynccontextmanager

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY is not set. Please configure it in your .env file."
    )
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_initial_admin()
    yield


app = FastAPI(lifespan=lifespan)

password_hash = PasswordHash.recommended()

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt


# Create database tables
Base.metadata.create_all(bind=engine)


# Create the initial production admin account
def create_initial_admin():

    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")

    # Skip bootstrap when admin credentials are not configured
    # (for example, during automated tests).
    if not admin_email and not admin_password:
        return

    if not admin_email or not admin_password:
        raise RuntimeError(
            "Both ADMIN_EMAIL and ADMIN_PASSWORD must be configured."
        )

    if len(admin_password) < 16:
        raise RuntimeError(
            "ADMIN_PASSWORD must contain at least 16 characters."
        )

    db = SessionLocal()

    try:
        existing_admin = db.query(models.User).filter(
            models.User.email == admin_email
        ).first()

        if existing_admin:
            existing_admin.role = "admin"
            db.commit()
            return

        new_admin = models.User(
            email=admin_email,
            hashed_password=password_hash.hash(admin_password),
            role="admin"
        )

        db.add(new_admin)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()



# Database connection function
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Student input format
class StudentCreate(BaseModel):
    name: str
    age: int
    course: str

class StudentResponse(BaseModel):
    id: int
    name: str
    age: int
    course: str

    model_config = ConfigDict(from_attributes=True)   

class StudentCreateResponse(BaseModel):
    message: str
    student: StudentResponse     

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if not any(char.isupper() for char in value):
            raise ValueError("Password must contain an uppercase letter")

        if not any(char.islower() for char in value):
            raise ValueError("Password must contain a lowercase letter")

        if not any(char.isdigit() for char in value):
            raise ValueError("Password must contain a number")

        return value

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)   

# Home API
@app.get("/")
def home():
    return {"message": "Student Management API is working!"}


@app.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):

    # Check if email already exists
    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Hash password
    hashed_password = password_hash.hash(user.password)

    # Create new user
    new_user = models.User(
        email=user.email,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email = payload.get("sub")

        if email is None:
            raise credentials_exception

    except jwt.InvalidTokenError:
        raise credentials_exception

    user = db.query(models.User).filter(
        models.User.email == email
    ).first()

    if user is None:
        raise credentials_exception

    return user

def require_admin(current_user: models.User = Depends(get_current_user)):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user

@app.get("/admin/dashboard")
def admin_dashboard(
    admin: models.User = Depends(require_admin)
):
    return {
        "message": "Welcome to Admin Dashboard",
        "admin_email": admin.email
    }


@app.get("/profile")
def get_profile(current_user: models.User = Depends(get_current_user)):
    return {
        "message": "You are authenticated!",
        "email": current_user.email,
        "role": current_user.role
    }


# Add student API - Admin only
@app.post("/students/", response_model=StudentCreateResponse)
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    admin: models.User = Depends(require_admin)
):

    new_student = models.Student(
        name=student.name,
        age=student.age,
        course=student.course
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Student added successfully!",
        "student": {
            "id": new_student.id,
            "name": new_student.name,
            "age": new_student.age,
            "course": new_student.course
        }
    }

# Update student API - Admin only
@app.put("/students/{student_id}", response_model=StudentCreateResponse)
def update_student(
    student_id: int,
    student: StudentCreate,
    db: Session = Depends(get_db),
    admin: models.User = Depends(require_admin)
):

    existing_student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    existing_student.name = student.name
    existing_student.age = student.age
    existing_student.course = student.course

    db.commit()
    db.refresh(existing_student)

    return {
        "message": "Student updated successfully!",
        "student": {
            "id": existing_student.id,
            "name": existing_student.name,
            "age": existing_student.age,
            "course": existing_student.course
        }
    }


# Delete student API - Admin only
@app.delete("/students/{student_id}", response_model=dict)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(require_admin)
):

    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    db.delete(student)
    db.commit()

    return {
        "message": "Student deleted successfully!"
    }


@app.get("/students/", response_model=list[StudentResponse])
def get_students(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    students = db.query(models.Student).offset(skip).limit(limit).all()

    return students


# Get student by ID API - Authenticated users
@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student_by_id(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


@app.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    existing_user = db.query(models.User).filter(
        models.User.email == form_data.username
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not password_hash.verify(
        form_data.password,
        existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={"sub": existing_user.email}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
