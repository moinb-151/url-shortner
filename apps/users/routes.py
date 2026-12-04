from fastapi import APIRouter, HTTPException, status

from config.session import SessionDep

from .schema import LoginResponse, UserCreate, UserLogin, UserResponse
from .security import create_tokens, hash_password, verify_password
from .service import create_user, get_user_by_email

router = APIRouter(prefix="/users", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a user",
    description=(
        "Create a user account. The password and confirmation must match. "
        "Registration does not require authentication."
    ),
    response_description="The newly created user account.",
    responses={
        status.HTTP_409_CONFLICT: {
            "description": "An account with this email address already exists.",
            "content": {
                "application/json": {
                    "example": {"detail": "Email already registered"}
                }
            },
        },
    },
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


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate a user",
    description=(
        "Verify an email address and password and return access and refresh JWTs. "
        "This endpoint does not require an existing bearer token."
    ),
    response_description="The access and refresh tokens.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "The email address or password is invalid.",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid email or password"}
                }
            },
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "The account exists but is inactive.",
            "content": {
                "application/json": {
                    "example": {"detail": "Account is inactive"}
                }
            },
        },
    },
)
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
