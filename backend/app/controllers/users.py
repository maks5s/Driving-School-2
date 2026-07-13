from fastapi import APIRouter, Depends
from pydantic import EmailStr

from core.schemas.instructor import InstructorDetailsSchema
from core.schemas.student import StudentDetailsSchema
from core.schemas.user import UserSchema, UserUpdateSchema, UserReadSchema, ChangePasswordBody
from dependencies import get_current_verified_user, get_current_admin_user, get_current_student_user, get_current_instructor_user
from services import UserService, StudentService, InstructorService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/admins/me", response_model=UserReadSchema)
async def get_admin_me(
    current_admin: UserSchema = Depends(get_current_admin_user),
):
    return current_admin


@router.get("/students/me", response_model=StudentDetailsSchema)
async def get_student_me(
    service: StudentService = Depends(),
    current_student: UserSchema = Depends(get_current_student_user),
):
    return await service.get_student_details(current_student.id)


@router.get("/instructors/me", response_model=InstructorDetailsSchema)
async def get_instructor_me(
    service: InstructorService = Depends(),
    current_instructor: UserSchema = Depends(get_current_instructor_user),
):
    return await service.get_instructor_details(current_instructor.id)


@router.put("/me", response_model=UserReadSchema)
async def update_me(
    data: UserUpdateSchema,
    service: UserService = Depends(),
    current_user: UserSchema = Depends(get_current_verified_user),
):
    return await service.update_user(current_user.id, data)


@router.put("/me/password", response_model=UserReadSchema)
async def change_password(
    body: ChangePasswordBody,
    service: UserService = Depends(),
    current_user: UserSchema = Depends(get_current_verified_user),
):
    return await service.update_user_password(current_user.id, body.old_password, body.new_password)


@router.get("/{email}", response_model=UserReadSchema)
async def get_user_by_email(
    email: EmailStr,
    service: UserService = Depends(),
    # _: UserSchema = Depends(get_current_verified_user),
):
    return await service.get_user_by_email(email)
