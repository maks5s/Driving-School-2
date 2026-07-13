from fastapi import APIRouter, Depends, UploadFile, File

from core.schemas.testing import (
    TestingSchema,
    TestingThemeSchema,
    TestingThemeStatsSchema,
    SubmitAnswerSchema,
)
from core.schemas.user import UserSchema
from dependencies import get_current_verified_user, get_current_admin_user
from services import TestingService

router = APIRouter(prefix="/testing", tags=["Testing"])


@router.post("/upload")
async def upload_test(
    file: UploadFile = File(...),
    service: TestingService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.upload_test(file)


@router.get("/themes", response_model=list[TestingThemeSchema])
async def get_themes(
    service: TestingService = Depends(),
    _: UserSchema = Depends(get_current_verified_user),
):
    return await service.get_themes()


@router.get("/stats", response_model=list[TestingThemeStatsSchema])
async def get_user_stats(
    service: TestingService = Depends(),
    current_user: UserSchema = Depends(get_current_verified_user),
):
    return await service.get_user_stats(current_user.id)


@router.get("/start", response_model=list[TestingSchema])
async def start_testing(
    service: TestingService = Depends(),
    _: UserSchema = Depends(get_current_verified_user),
):
    return await service.start_testing()


@router.get("/theme/{theme_id}", response_model=list[TestingSchema])
async def get_questions_by_theme(
    theme_id: int,
    service: TestingService = Depends(),
    _: UserSchema = Depends(get_current_verified_user),
):
    return await service.get_questions_by_theme(theme_id)


@router.get("/theme/{theme_id}/unanswered", response_model=list[TestingSchema])
async def get_unanswered_by_theme(
    theme_id: int,
    service: TestingService = Depends(),
    current_user: UserSchema = Depends(get_current_verified_user),
):
    return await service.get_unanswered_by_theme(theme_id, current_user.id)


@router.get("/theme/{theme_id}/incorrect", response_model=list[TestingSchema])
async def get_incorrect_by_theme(
    theme_id: int,
    service: TestingService = Depends(),
    current_user: UserSchema = Depends(get_current_verified_user),
):
    return await service.get_incorrect_by_theme(theme_id, current_user.id)


@router.post("/answer")
async def submit_answer(
    body: SubmitAnswerSchema,
    service: TestingService = Depends(),
    current_user: UserSchema = Depends(get_current_verified_user),
):
    return await service.submit_answer(body.test_id, body.correct, current_user.id)
