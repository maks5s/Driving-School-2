from fastapi import APIRouter, Depends
from fastapi.responses import Response

from core.schemas.schedule import ScheduleExportSchema, ScheduleGetSchema, GroupScheduleViewSchema, PracticeScheduleViewSchema
from core.schemas.user import UserSchema
from dependencies import get_current_verified_user
from services.schedule_export_service import ScheduleExportService
from services.schedule_service import GroupService as ScheduleService

router = APIRouter(prefix="/schedule", tags=["Schedule"])


@router.post("/", response_model=list[GroupScheduleViewSchema | PracticeScheduleViewSchema])
async def get_schedule(
    data: ScheduleGetSchema,
    service: ScheduleService = Depends(),
    _: UserSchema = Depends(get_current_verified_user),
):
    return await service.get_schedule(data)


@router.post("/export", response_class=Response)
async def export_schedule(
    data: ScheduleExportSchema,
    service: ScheduleExportService = Depends(),
    _: UserSchema = Depends(get_current_verified_user),
):
    pdf_bytes = await service.export_to_pdf(data)
    filename = f"schedule_{data.entity_type.value}_{data.entity_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
