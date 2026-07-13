import io
import json
import mimetypes
import zipfile
from pathlib import Path

from fastapi import Depends, HTTPException, UploadFile, status
from pydantic import ValidationError

from core.config import settings
from core.minio_helper import minio_client
from core.schemas.testing import (
    TestingCreateSchema,
    TestingSchema,
    TestingThemeSchema,
    TestingThemeStatsSchema,
    TestingUploadSchema,
)
from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from dependencies import get_uow


class TestingService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def upload_test(self, file: UploadFile) -> dict:
        if not file.filename or not file.filename.endswith(".zip"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Файл має бути .zip архівом",
            )

        zip_bytes = await file.read()

        try:
            zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
        except zipfile.BadZipFile:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Завантажений файл не є валідним zip архівом",
            )

        zip_names = set(zf.namelist())

        if settings.tests.archive_tests_filename not in zip_names:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Zip архів має містити tests.json в кореневому каталозі",
            )

        try:
            raw_json = json.loads(zf.read("tests.json").decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"tests.json не є валідним JSON: {e}",
            )

        try:
            upload_data = TestingUploadSchema.model_validate(raw_json)
        except ValidationError as e:
            errors = []
            for err in e.errors():
                loc = " -> ".join(str(part) for part in err["loc"])
                errors.append(f"[{loc}]: {err['msg']}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"message": "Помилка валідації tests.json", "errors": errors},
            )

        for i, item in enumerate(upload_data.tests):
            if item.image_path is not None and item.image_path not in zip_names:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Тест #{i + 1}: шлях до зображення '{item.image_path}' не знайдено в zip архіві",
                )

        # Clear existing MinIO objects
        existing = list(minio_client.list_objects(settings.minio.bucket, recursive=True))
        for obj in existing:
            minio_client.remove_object(settings.minio.bucket, obj.object_name)

        # Upload images to MinIO
        for item in upload_data.tests:
            if item.image_path is not None:
                filename = Path(item.image_path).name
                data = zf.read(item.image_path)
                content_type, _ = mimetypes.guess_type(filename)
                minio_client.put_object(
                    settings.minio.bucket,
                    filename,
                    io.BytesIO(data),
                    length=len(data),
                    content_type=content_type or "application/octet-stream",
                )

        async with self.uow as uow:
            # Clear all three tables (order matters due to FK constraints)
            await uow.testing.delete_all_answers()
            await uow.testing.delete_all()
            await uow.testing.delete_all_themes()

            # Build theme dict and insert themes on demand
            theme_dict: dict[str, int] = {}
            for item in upload_data.tests:
                if item.theme not in theme_dict:
                    theme = await uow.testing.create_theme(item.theme)
                    theme_dict[item.theme] = theme.id

            create_items = [
                TestingCreateSchema(
                    theme_id=theme_dict[item.theme],
                    question=item.question,
                    options=[opt.model_dump() for opt in item.options],
                    answer_id=item.answer_id,
                    image_url=Path(item.image_path).name if item.image_path else None,
                )
                for item in upload_data.tests
            ]

            await uow.testing.create_bulk(create_items)

        return {"uploaded": len(create_items), "themes": len(theme_dict)}

    def _attach_image_urls(self, questions: list[TestingSchema]) -> list[TestingSchema]:
        for question in questions:
            if question.image_url is not None:
                question.image_url = (
                    f"{settings.minio.public_url}/{settings.minio.bucket}/{question.image_url}"
                )
        return questions

    async def start_testing(self) -> list[TestingSchema]:
        async with self.uow as uow:
            questions = await uow.testing.get_random(settings.tests.tests_amount)

        if len(questions) < settings.tests.tests_amount:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Недостатньо питань в базі даних: знайдено {len(questions)}, "
                       f"необхідно {settings.tests.tests_amount}",
            )

        return self._attach_image_urls(questions)

    async def get_questions_by_theme(self, theme_id: int) -> list[TestingSchema]:
        async with self.uow as uow:
            questions = await uow.testing.get_by_theme(theme_id)
        return self._attach_image_urls(questions)

    async def get_unanswered_by_theme(self, theme_id: int, user_id: int) -> list[TestingSchema]:
        async with self.uow as uow:
            questions = await uow.testing.get_unanswered_by_theme(theme_id, user_id)
        return self._attach_image_urls(questions)

    async def get_incorrect_by_theme(self, theme_id: int, user_id: int) -> list[TestingSchema]:
        async with self.uow as uow:
            questions = await uow.testing.get_incorrect_by_theme(theme_id, user_id)
        return self._attach_image_urls(questions)

    async def submit_answer(self, test_id: int, correct: bool, user_id: int) -> dict:
        async with self.uow as uow:
            test = await uow.testing.get_by_id(test_id)
            if test is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Питання не знайдено",
                )
            await uow.testing.submit_answer(test_id, test.theme_id, user_id, correct)
        return {"status": "ok"}

    async def get_themes(self) -> list[TestingThemeSchema]:
        async with self.uow as uow:
            return await uow.testing.get_all_themes()

    async def get_user_stats(self, user_id: int) -> list[TestingThemeStatsSchema]:
        async with self.uow as uow:
            return await uow.testing.get_theme_stats(user_id)
