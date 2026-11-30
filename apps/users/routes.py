from fastapi import APIRouter, HTTPException, status

from config.session import SessionDep

from .schema import LoginResponse, UserCreate, UserLogin, UserResponse
from .security import create_tokens, hash_password, verify_password
from .service import create_user, get_user_by_email

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(user_data: UserCreate, db: SessionDep):
    existing_email = await get_user_by_email(db, user_data.email)

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    hashed_password = hash_password(user_data.password)

    user = await create_user(
        db=db,
        user_data=user_data,
        hashed_password=hashed_password,
    )

    return user


@router.post("/login", response_model=LoginResponse, status_code=status.HTTP_200_OK)
async def login_user(credentials: UserLogin, db: SessionDep):
    user = await get_user_by_email(db, credentials.email)

    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    tokens = create_tokens(subject=str(user.id))

    return tokens
