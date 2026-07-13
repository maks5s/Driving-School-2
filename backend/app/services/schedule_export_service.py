import io
import os
from datetime import date

from fastapi import Depends, HTTPException, status
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import HRFlowable, SimpleDocTemplate, Spacer, Table, TableStyle, Paragraph

from core.enums import ScheduleEntityType
from core.schemas.schedule import ScheduleExportSchema
from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from dependencies import get_uow

_FONT_REGISTERED = False
_FONT_NAME = "Helvetica"
_FONT_BOLD = "Helvetica-Bold"

_MONTHS_UK = [
    "",
    "січня", "лютого", "березня", "квітня", "травня", "червня",
    "липня", "серпня", "вересня", "жовтня", "листопада", "грудня",
]

_WEEKDAYS_UK = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"]

_COL_WIDTHS = [0.75*cm, 2.7*cm, 1.8*cm, 2.9*cm, 2.8*cm, 5.0*cm, 5.2*cm, 5.55*cm]


def _ensure_fonts() -> tuple[str, str]:
    global _FONT_REGISTERED, _FONT_NAME, _FONT_BOLD
    if _FONT_REGISTERED:
        return _FONT_NAME, _FONT_BOLD

    candidates = [
        ("C:\\Windows\\Fonts\\arial.ttf", "C:\\Windows\\Fonts\\arialbd.ttf"),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        ("/usr/share/fonts/truetype/freefont/FreeSans.ttf", "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"),
    ]
    for regular, bold in candidates:
        if os.path.exists(regular):
            pdfmetrics.registerFont(TTFont("ScheduleFont", regular))
            bold_path = bold if os.path.exists(bold) else regular
            pdfmetrics.registerFont(TTFont("ScheduleFontBold", bold_path))
            _FONT_NAME = "ScheduleFont"
            _FONT_BOLD = "ScheduleFontBold"
            break

    _FONT_REGISTERED = True
    return _FONT_NAME, _FONT_BOLD


def _name_short(first_name: str, last_name: str, patronymic: str | None) -> str:
    result = f"{last_name} {first_name[0]}."
    if patronymic:
        result += f" {patronymic[0]}."
    return result


def _date_label(start: date, end: date) -> str:
    return (
        f"{start.day} {_MONTHS_UK[start.month]} {start.year}"
        f" — {end.day} {_MONTHS_UK[end.month]} {end.year}"
    )


def _require_date_range(data: ScheduleExportSchema) -> tuple[date, date]:
    if not data.start_date or not data.end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Потрібен діапазон дат",
        )
    return data.start_date, data.end_date


def _build_pdf(rows: list[dict], entity_label: str, period_label: str) -> bytes:
    fn, fb = _ensure_fonts()

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=landscape(A4),
        leftMargin=1.5*cm,
        rightMargin=1.5*cm,
        topMargin=1.5*cm,
        bottomMargin=2.0*cm,
        title="Розклад занять",
    )

    PRIMARY = colors.HexColor("#1E3A8A")
    ALT_BG = colors.HexColor("#EFF6FF")
    THEORY_BG = colors.HexColor("#DCFCE7")
    THEORY_FG = colors.HexColor("#166534")
    PRACTICE_BG = colors.HexColor("#DBEAFE")
    PRACTICE_FG = colors.HexColor("#1E40AF")
    BORDER = colors.HexColor("#CBD5E1")
    today = date.today()

    title_st = ParagraphStyle("T", fontName=fb, fontSize=16, leading=20, alignment=1, spaceAfter=4)
    sub_st = ParagraphStyle("S", fontName=fn, fontSize=10, leading=14, alignment=1, spaceAfter=2)

    story = [
        Paragraph("Розклад занять", title_st),
        Paragraph(entity_label, sub_st),
        Paragraph(f"Діапазон: {period_label}", sub_st),
        Paragraph(
            f"Дата формування: {today.day} {_MONTHS_UK[today.month]} {today.year} р.",
            sub_st,
        ),
        Spacer(1, 0.25*cm),
        HRFlowable(width="100%", thickness=1.5, color=PRIMARY),
        Spacer(1, 0.25*cm),
    ]

    table_data = [["№", "Дата", "День", "Час", "Тип", "Інструктор", "Кабінет / ТЗ", "Примітки"]]
    for idx, row in enumerate(rows, 1):
        d: date = row["date"]
        table_data.append([
            str(idx),
            d.strftime("%d.%m.%Y"),
            _WEEKDAYS_UK[d.weekday()],
            f"{row['start_time'].strftime('%H:%M')}–{row['end_time'].strftime('%H:%M')}",
            row["type"],
            row["instructor"],
            row["location"],
            row.get("extra", ""),
        ])

    table = Table(table_data, colWidths=_COL_WIDTHS, repeatRows=1)

    ts = TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), fb),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
        ("LINEBELOW", (0, 0), (-1, 0), 2, PRIMARY),
        ("FONTNAME", (0, 1), (-1, -1), fn),
        ("FONTSIZE", (0, 1), (-1, -1), 8.5),
        ("ALIGN", (0, 1), (0, -1), "CENTER"),
        ("TOPPADDING", (0, 1), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
    ])

    for i in range(2, len(table_data), 2):
        ts.add("BACKGROUND", (0, i), (-1, i), ALT_BG)

    for i, row in enumerate(rows, 1):
        if row["type"] == "Теоретичне":
            ts.add("BACKGROUND", (4, i), (4, i), THEORY_BG)
            ts.add("TEXTCOLOR", (4, i), (4, i), THEORY_FG)
        else:
            ts.add("BACKGROUND", (4, i), (4, i), PRACTICE_BG)
            ts.add("TEXTCOLOR", (4, i), (4, i), PRACTICE_FG)

    table.setStyle(ts)
    story.append(table)

    def _footer(canvas, doc):
        canvas.saveState()
        canvas.setFont(fn, 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawRightString(doc.width + doc.leftMargin, 0.75*cm, f"Стор. {doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buf.getvalue()


class ScheduleExportService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def export_to_pdf(self, data: ScheduleExportSchema) -> bytes:
        match data.entity_type:
            case ScheduleEntityType.STUDENT:
                return await self._export_student(data)
            case ScheduleEntityType.INSTRUCTOR:
                return await self._export_instructor(data)
            case ScheduleEntityType.GROUP:
                return await self._export_group(data)
            case ScheduleEntityType.CABINET:
                return await self._export_cabinet(data)
            case ScheduleEntityType.VEHICLE:
                return await self._export_vehicle(data)

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Непідтримуваний тип сутності",
        )

    async def _export_student(self, data: ScheduleExportSchema) -> bytes:
        student_id = data.entity_id
        async with self.uow as uow:
            student = await uow.users.get_by_id(student_id)
            if not student:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Студента не знайдено")

            if data.study_plan_id:
                plan = await uow.students.get_plan_by_id(data.study_plan_id)
                if not plan:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Навчальний план не знайдено")
                if plan.student_id != student_id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Навчальний план не належить цьому студенту",
                    )
                group_schedules = await uow.group_schedules.get_all_by_group(plan.group_id)
                practice_schedules = await uow.practice_schedules.get_all_by_student_and_category_transmission(
                    student_id, plan.category_id, plan.transmission_id
                )
                period_label = "Весь курс"
            else:
                start, end = _require_date_range(data)
                group_schedules = await uow.group_schedules.get_by_student_in_date_range(start, end, student_id)
                practice_schedules = await uow.practice_schedules.get_by_student_in_date_range(start, end, student_id)
                period_label = _date_label(start, end)

            if not group_schedules and not practice_schedules:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Занять у вибраному діапазоні не знайдено",
                )

            i_ids = {g.instructor_id for g in group_schedules} | {p.instructor_id for p in practice_schedules}
            c_ids = {g.cabinet_id for g in group_schedules}
            g_ids = {g.group_id for g in group_schedules}
            v_ids = {p.vehicle_id for p in practice_schedules}

            instructors = {i: await uow.users.get_by_id(i) for i in i_ids}
            cabinets = {i: await uow.cabinets.get_by_id(i) for i in c_ids}
            groups = {i: await uow.groups.get_by_id(i) for i in g_ids}
            vehicles = {i: await uow.vehicles.get_by_id(i) for i in v_ids}

            rows = []
            for g in group_schedules:
                inst = instructors[g.instructor_id]
                rows.append({
                    "date": g.date,
                    "start_time": g.start_time,
                    "end_time": g.end_time,
                    "type": "Теоретичне",
                    "instructor": _name_short(inst.first_name, inst.last_name, inst.patronymic),
                    "location": f"Кабінет: {cabinets[g.cabinet_id].name}",
                    "extra": f"Група: {groups[g.group_id].name}",
                })
            for p in practice_schedules:
                inst = instructors[p.instructor_id]
                v = vehicles[p.vehicle_id]
                rows.append({
                    "date": p.date,
                    "start_time": p.start_time,
                    "end_time": p.end_time,
                    "type": "Практичне",
                    "instructor": _name_short(inst.first_name, inst.last_name, inst.patronymic),
                    "location": f"{v.brand} {v.model} ({v.license_plate})",
                    "extra": "",
                })

            rows.sort(key=lambda r: (r["date"], r["start_time"]))
            return _build_pdf(
                rows,
                f"Студент: {_name_short(student.first_name, student.last_name, student.patronymic)}",
                period_label,
            )

    async def _export_instructor(self, data: ScheduleExportSchema) -> bytes:
        start, end = _require_date_range(data)
        instructor_id = data.entity_id
        async with self.uow as uow:
            instructor = await uow.users.get_by_id(instructor_id)
            if not instructor:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Інструктора не знайдено")

            group_schedules = await uow.group_schedules.get_by_instructor_in_date_range(start, end, instructor_id)
            practice_schedules = await uow.practice_schedules.get_by_instructor_in_date_range(start, end, instructor_id)

            if not group_schedules and not practice_schedules:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Занять у вибраному діапазоні не знайдено",
                )

            s_ids = {p.student_id for p in practice_schedules}
            c_ids = {g.cabinet_id for g in group_schedules}
            g_ids = {g.group_id for g in group_schedules}
            v_ids = {p.vehicle_id for p in practice_schedules}

            students = {i: await uow.users.get_by_id(i) for i in s_ids}
            cabinets = {i: await uow.cabinets.get_by_id(i) for i in c_ids}
            groups = {i: await uow.groups.get_by_id(i) for i in g_ids}
            vehicles = {i: await uow.vehicles.get_by_id(i) for i in v_ids}

            rows = []
            for g in group_schedules:
                rows.append({
                    "date": g.date,
                    "start_time": g.start_time,
                    "end_time": g.end_time,
                    "type": "Теоретичне",
                    "instructor": _name_short(instructor.first_name, instructor.last_name, instructor.patronymic),
                    "location": f"Кабінет: {cabinets[g.cabinet_id].name}",
                    "extra": f"Група: {groups[g.group_id].name}",
                })
            for p in practice_schedules:
                v = vehicles[p.vehicle_id]
                st = students[p.student_id]
                rows.append({
                    "date": p.date,
                    "start_time": p.start_time,
                    "end_time": p.end_time,
                    "type": "Практичне",
                    "instructor": _name_short(instructor.first_name, instructor.last_name, instructor.patronymic),
                    "location": f"{v.brand} {v.model} ({v.license_plate})",
                    "extra": f"Студент: {_name_short(st.first_name, st.last_name, st.patronymic)}",
                })

            rows.sort(key=lambda r: (r["date"], r["start_time"]))
            return _build_pdf(
                rows,
                f"Інструктор: {_name_short(instructor.first_name, instructor.last_name, instructor.patronymic)}",
                _date_label(start, end),
            )

    async def _export_group(self, data: ScheduleExportSchema) -> bytes:
        group_id = data.entity_id
        async with self.uow as uow:
            group = await uow.groups.get_by_id(group_id)
            if not group:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено")

            if data.export_all:
                group_schedules = await uow.group_schedules.get_all_by_group(group_id)
                period_label = "Весь розклад групи"
            else:
                start, end = _require_date_range(data)
                group_schedules = await uow.group_schedules.get_by_group_in_date_range(start, end, group_id)
                period_label = _date_label(start, end)

            if not group_schedules:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Занять у вибраному діапазоні не знайдено",
                )

            c_ids = {g.cabinet_id for g in group_schedules}
            i_ids = {g.instructor_id for g in group_schedules}

            cabinets = {i: await uow.cabinets.get_by_id(i) for i in c_ids}
            instructors = {i: await uow.users.get_by_id(i) for i in i_ids}

            rows = []
            for g in group_schedules:
                inst = instructors[g.instructor_id]
                rows.append({
                    "date": g.date,
                    "start_time": g.start_time,
                    "end_time": g.end_time,
                    "type": "Теоретичне",
                    "instructor": _name_short(inst.first_name, inst.last_name, inst.patronymic),
                    "location": f"Кабінет: {cabinets[g.cabinet_id].name}",
                    "extra": "",
                })

            rows.sort(key=lambda r: (r["date"], r["start_time"]))
            return _build_pdf(rows, f"Група: {group.name}", period_label)

    async def _export_cabinet(self, data: ScheduleExportSchema) -> bytes:
        start, end = _require_date_range(data)
        cabinet_id = data.entity_id
        async with self.uow as uow:
            cabinet = await uow.cabinets.get_by_id(cabinet_id)
            if not cabinet:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Кабінет не знайдено")

            group_schedules = await uow.group_schedules.get_by_cabinet_in_date_range(start, end, cabinet_id)

            if not group_schedules:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Занять у вибраному діапазоні не знайдено",
                )

            g_ids = {g.group_id for g in group_schedules}
            i_ids = {g.instructor_id for g in group_schedules}

            groups = {i: await uow.groups.get_by_id(i) for i in g_ids}
            instructors = {i: await uow.users.get_by_id(i) for i in i_ids}

            rows = []
            for g in group_schedules:
                inst = instructors[g.instructor_id]
                rows.append({
                    "date": g.date,
                    "start_time": g.start_time,
                    "end_time": g.end_time,
                    "type": "Теоретичне",
                    "instructor": _name_short(inst.first_name, inst.last_name, inst.patronymic),
                    "location": f"Кабінет: {cabinet.name}",
                    "extra": f"Група: {groups[g.group_id].name}",
                })

            rows.sort(key=lambda r: (r["date"], r["start_time"]))
            return _build_pdf(rows, f"Кабінет: {cabinet.name}", _date_label(start, end))

    async def _export_vehicle(self, data: ScheduleExportSchema) -> bytes:
        start, end = _require_date_range(data)
        vehicle_id = data.entity_id
        async with self.uow as uow:
            vehicle = await uow.vehicles.get_by_id(vehicle_id)
            if not vehicle:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Транспортний засіб не знайдено",
                )

            practice_schedules = await uow.practice_schedules.get_by_vehicle_in_date_range(start, end, vehicle_id)

            if not practice_schedules:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Занять у вибраному діапазоні не знайдено",
                )

            s_ids = {p.student_id for p in practice_schedules}
            i_ids = {p.instructor_id for p in practice_schedules}

            students = {i: await uow.users.get_by_id(i) for i in s_ids}
            instructors = {i: await uow.users.get_by_id(i) for i in i_ids}

            rows = []
            for p in practice_schedules:
                inst = instructors[p.instructor_id]
                st = students[p.student_id]
                rows.append({
                    "date": p.date,
                    "start_time": p.start_time,
                    "end_time": p.end_time,
                    "type": "Практичне",
                    "instructor": _name_short(inst.first_name, inst.last_name, inst.patronymic),
                    "location": f"{vehicle.brand} {vehicle.model} ({vehicle.license_plate})",
                    "extra": f"Студент: {_name_short(st.first_name, st.last_name, st.patronymic)}",
                })

            rows.sort(key=lambda r: (r["date"], r["start_time"]))
            return _build_pdf(
                rows,
                f"ТЗ: {vehicle.brand} {vehicle.model} ({vehicle.license_plate})",
                _date_label(start, end),
            )
