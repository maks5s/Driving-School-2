from fastapi import APIRouter, Depends, status, BackgroundTasks

from core.config import settings
from core.schemas.token import TokenInfo
from core.schemas.user import UserCreateSchema, UserLoginSchema, UserReadSchema, InstructorCreateSchema
from dependencies import get_current_admin_user
from services import AuthService, UserService

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserReadSchema)
async def register_student(
    data: UserCreateSchema,
    background_tasks: BackgroundTasks,
    service: UserService = Depends(),
):
    return await service.create_user(data, settings.roles.student, background_tasks)


@router.post("/register/instructor", status_code=status.HTTP_201_CREATED, response_model=UserReadSchema)
async def register_instructor(
    data: InstructorCreateSchema,
    background_tasks: BackgroundTasks,
    service: UserService = Depends(),
    _: dict = Depends(get_current_admin_user),
):
    return await service.create_user(
        UserCreateSchema(
            email=data.email,
            first_name=data.first_name,
            last_name=data.last_name,
            patronymic=data.patronymic,
            birthday=data.birthday,
            password=str(data.patronymic),
        ),
        settings.roles.instructor,
        background_tasks
    )


@router.post("/login", response_model=TokenInfo)
async def login(
    data: UserLoginSchema,
    background_tasks: BackgroundTasks,
    service: AuthService = Depends(),
):
    return await service.login(data, background_tasks)


@router.post("/verify-email/{token}", status_code=status.HTTP_204_NO_CONTENT)
async def verify_email(
    token: str,
    service: AuthService = Depends(),
):
    await service.verify_email(token)
