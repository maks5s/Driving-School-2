import { useState, useEffect } from 'react';
import Select from 'react-select';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import CheckIcon from '@mui/icons-material/Check';
import CloseIcon from '@mui/icons-material/Close';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import EditIcon from '@mui/icons-material/Edit';
import CalendarMonthIcon from '@mui/icons-material/CalendarMonth';
import {
  getStudents,
  getStudentDetails,
  updateStudyPlan,
  getInstructorsByQualification,
  generatePracticeSchedule,
  confirmPracticeSchedule,
  fetchGeneratedSlotParams,
} from '../api/students';
import { getCategoryTransmissions } from '../api/instructors';
import { addDuration } from '../components/schedule/scheduleUtils';

const SORT_OPTIONS = [
  { value: 'email', label: 'Email' },
  { value: 'last_name', label: 'Прізвищем' },
  { value: 'first_name', label: "Ім'ям" },
];
const PAGE_SIZES = [25, 50, 100];

const selectStyles = {
  control: (base, state) => ({
    ...base,
    borderColor: state.isFocused ? '#1d4ed8' : '#d1d5db',
    boxShadow: state.isFocused ? '0 0 0 2px rgba(29,78,216,0.15)' : 'none',
    borderRadius: 8,
    minHeight: 38,
    fontSize: 14,
    '&:hover': { borderColor: '#94a3b8' },
  }),
  option: (base, state) => ({
    ...base,
    fontSize: 14,
    backgroundColor: state.isSelected ? '#1d4ed8' : state.isFocused ? '#f1f5f9' : 'white',
    color: state.isSelected ? 'white' : '#1e293b',
    cursor: 'pointer',
  }),
  placeholder: (base) => ({ ...base, color: '#94a3b8' }),
  singleValue: (base) => ({ ...base, color: '#1e293b' }),
  menu: (base) => ({
    ...base,
    borderRadius: 8,
    boxShadow: '0 4px 16px rgba(0,0,0,0.10)',
    border: '1px solid #e2e8f0',
    overflow: 'hidden',
  }),
  menuList: (base) => ({ ...base, padding: 4 }),
  menuPortal: (base) => ({ ...base, zIndex: 9999 }),
};

function getTomorrow() {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  return d.toISOString().split('T')[0];
}

function computeSlotDuration(slot) {
  if (!slot?.start_time || !slot?.end_time) return '01:00:00';
  const [sh, sm] = slot.start_time.split(':').map(Number);
  const [eh, em] = slot.end_time.split(':').map(Number);
  const diff = eh * 60 + em - (sh * 60 + sm);
  const h = Math.floor(diff / 60);
  const m = diff % 60;
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:00`;
}

const EMPTY_GEN_FORM = {
  start_date: '',
  end_date: '',
  schedules_per_day: 1,
  include_weekends: false,
  instructor_id: null,
};

const inputCls =
  'px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white w-full';

export default function AdminStudentsPage() {
  // ── Filters ──
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [catTransFilter, setCatTransFilter] = useState('');
  const [isStudying, setIsStudying] = useState(false);
  const [onlyWithoutSchedule, setOnlyWithoutSchedule] = useState(false);
  const [sortBy, setSortBy] = useState('email');
  const [sortOrder, setSortOrder] = useState('asc');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  // ── Table data ──
  const [students, setStudents] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);
  const [catTransOptions, setCatTransOptions] = useState([]);

  // ── Info modal ──
  const [infoModal, setInfoModal] = useState({ open: false, student: null });

  // ── Edit plan modal ──
  const [editPlanModal, setEditPlanModal] = useState({ open: false, plan: null });
  const [editPlanForm, setEditPlanForm] = useState({ passed_theory: false, passed_practice: false });
  const [editPlanLoading, setEditPlanLoading] = useState(false);
  const [confirmChange, setConfirmChange] = useState(null);

  // ── Generate schedule modal ──
  const [genModal, setGenModal] = useState({ open: false, studyPlan: null });
  const [genForm, setGenForm] = useState(EMPTY_GEN_FORM);
  const [genInstructors, setGenInstructors] = useState([]);
  const [genInstructorsLoading, setGenInstructorsLoading] = useState(false);
  const [genLoading, setGenLoading] = useState(false);

  // ── Preview modal ──
  const [previewModal, setPreviewModal] = useState({ open: false, studyPlanId: null, slots: [] });
  const [confirmScheduleLoading, setConfirmScheduleLoading] = useState(false);

  // ── Edit slot modal ──
  const [editSlotModal, setEditSlotModal] = useState({ open: false, slotIndex: -1 });
  const [editSlotForm, setEditSlotForm] = useState({
    date: '',
    start_time: null,
    vehicle_id: null,
    instructor_id: null,
  });
  const [slotParams, setSlotParams] = useState({ start_times: [], vehicles: [], instructors: [] });
  const [slotParamsLoading, setSlotParamsLoading] = useState(false);

  useEffect(() => {
    getCategoryTransmissions({ page_size: 100 })
      .then(({ data }) => setCatTransOptions(data.category_transmissions || []))
      .catch(() => {});
  }, []);

  useEffect(() => {
    const t = setTimeout(() => {
      setSearch(searchInput);
      setPage(1);
    }, 400);
    return () => clearTimeout(t);
  }, [searchInput]);

  useEffect(() => {
    let cancelled = false;
    const params = {
      sort_by: sortBy,
      sort_order: sortOrder,
      page_size: pageSize,
      page_number: page,
      only_without_schedule: onlyWithoutSchedule,
    };
    if (search.trim()) params.search = search.trim();
    if (catTransFilter) {
      const [cId, tId] = catTransFilter.split('_').map(Number);
      params.category_id = cId;
      params.transmission_id = tId;
    }
    if (isStudying) params.is_studying = true;

    (async () => {
      setLoading(true);
      try {
        const { data } = await getStudents(params);
        if (cancelled) return;
        setStudents(data.students || []);
        setTotal(data.total_students || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити студентів');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [search, catTransFilter, isStudying, onlyWithoutSchedule, sortBy, sortOrder, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  // ── Info modal ──
  const handleOpenInfo = async (student) => {
    try {
      const { data } = await getStudentDetails(student.student_id);
      setInfoModal({ open: true, student: data });
    } catch {
      toast.error('Не вдалося завантажити деталі студента');
    }
  };

  const refreshStudentInfo = async (studentId) => {
    try {
      const { data } = await getStudentDetails(studentId);
      setInfoModal((prev) => ({ ...prev, student: data }));
    } catch {}
  };

  // ── Edit plan ──
  const handleOpenEditPlan = (plan) => {
    setEditPlanForm({ passed_theory: plan.passed_theory, passed_practice: plan.passed_practice });
    setConfirmChange(null);
    setEditPlanModal({ open: true, plan });
  };

  const handlePlanCheckbox = (field) => {
    setConfirmChange({ field });
  };

  const handleConfirmPlanChange = () => {
    setEditPlanForm((prev) => ({ ...prev, [confirmChange.field]: true }));
    setConfirmChange(null);
  };

  const handleSaveEditPlan = async () => {
    setEditPlanLoading(true);
    try {
      await updateStudyPlan(editPlanModal.plan.id, {
        passed_theory: editPlanForm.passed_theory,
        passed_practice: editPlanForm.passed_practice,
      });
      toast.success('Навчальний план оновлено');
      setEditPlanModal({ open: false, plan: null });
      if (infoModal.open && infoModal.student) {
        await refreshStudentInfo(infoModal.student.student_id);
      }
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor shows toast
    } finally {
      setEditPlanLoading(false);
    }
  };

  // ── Generate schedule ──
  const handleOpenGenModal = async (studyPlan) => {
    setGenForm({ ...EMPTY_GEN_FORM, start_date: getTomorrow() });
    setGenInstructors([]);
    setGenModal({ open: true, studyPlan });
    setGenInstructorsLoading(true);
    try {
      const { data } = await getInstructorsByQualification(
        studyPlan.category_id,
        studyPlan.transmission_id,
      );
      setGenInstructors(Array.isArray(data) ? data : []);
    } catch {
      toast.error('Не вдалося завантажити інструкторів');
    } finally {
      setGenInstructorsLoading(false);
    }
  };

  const handleGenerate = async () => {
    if (!genForm.start_date) { toast.error("Дата початку обов'язкова"); return; }
    if (!genForm.end_date) { toast.error("Дата закінчення обов'язкова"); return; }
    if (genForm.end_date <= genForm.start_date) {
      toast.error('Дата закінчення має бути після дати початку');
      return;
    }
    setGenLoading(true);
    try {
      const { data } = await generatePracticeSchedule({
        study_plan_id: genModal.studyPlan.id,
        start_date: genForm.start_date,
        end_date: genForm.end_date,
        schedules_per_day: genForm.schedules_per_day,
        include_weekends: genForm.include_weekends,
        instructor_id: genForm.instructor_id,
      });
      const slots = Array.isArray(data) ? data : [];
      if (slots.length === 0) {
        toast.warn('За вказаними параметрами не вдалося згенерувати жодного слоту');
        return;
      }
      setPreviewModal({ open: true, studyPlanId: genModal.studyPlan.id, slots });
      setGenModal({ open: false, studyPlan: null });
    } catch {
      // axios interceptor shows toast
    } finally {
      setGenLoading(false);
    }
  };

  // ── Confirm generated schedule ──
  const handleConfirmSchedule = async () => {
    const slotsPayload = previewModal.slots.map((s) => ({
      date: s.date,
      start_time: s.start_time,
      end_time: s.end_time,
      instructor_id: s.instructor?.id ?? null,
      vehicle_id: s.vehicle?.id ?? null,
    }));
    setConfirmScheduleLoading(true);
    try {
      await confirmPracticeSchedule(previewModal.studyPlanId, slotsPayload);
      toast.success('Розклад практики збережено');
      setPreviewModal({ open: false, studyPlanId: null, slots: [] });
      if (infoModal.open && infoModal.student) {
        await refreshStudentInfo(infoModal.student.student_id);
      }
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor shows toast
    } finally {
      setConfirmScheduleLoading(false);
    }
  };

  // ── Edit generated slot ──
  const fetchSlotParams = async (form, slotIndex, currentSlots, studyPlanId) => {
    const otherSchedules = currentSlots
      .filter((_, i) => i !== slotIndex)
      .map((s) => ({
        date: s.date,
        start_time: s.start_time,
        end_time: s.end_time,
        vehicle_id: s.vehicle?.id ?? null,
        instructor_id: s.instructor?.id ?? null,
      }));
    setSlotParamsLoading(true);
    try {
      const { data } = await fetchGeneratedSlotParams(studyPlanId, {
        date: form.date,
        start_time: form.start_time || null,
        vehicle_id: form.vehicle_id ?? null,
        instructor_id: form.instructor_id ?? null,
        other_schedules: otherSchedules,
      });
      const newVehicles = data.vehicles || [];
      const newInstructors = data.instructors || [];
      setSlotParams({
        start_times: data.start_times || [],
        vehicles: newVehicles,
        instructors: newInstructors,
      });
      setEditSlotForm((prev) => ({
        ...prev,
        vehicle_id: newVehicles.some((v) => v.id === prev.vehicle_id) ? prev.vehicle_id : null,
        instructor_id: newInstructors.some((i) => i.id === prev.instructor_id) ? prev.instructor_id : null,
      }));
    } catch {
      // axios interceptor shows toast
    } finally {
      setSlotParamsLoading(false);
    }
  };

  const handleOpenEditSlot = (slotIndex) => {
    const slot = previewModal.slots[slotIndex];
    const form = {
      date: slot.date,
      start_time: slot.start_time,
      vehicle_id: slot.vehicle?.id ?? null,
      instructor_id: slot.instructor?.id ?? null,
    };
    setEditSlotForm(form);
    setSlotParams({ start_times: [], vehicles: [], instructors: [] });
    setEditSlotModal({ open: true, slotIndex });
    fetchSlotParams(form, slotIndex, previewModal.slots, previewModal.studyPlanId);
  };

  const handleSlotFieldChange = (field, value, resetFields) => {
    const newForm = { ...editSlotForm, [field]: value };
    if (resetFields) resetFields.forEach((f) => { newForm[f] = null; });
    setEditSlotForm(newForm);
    fetchSlotParams(
      newForm,
      editSlotModal.slotIndex,
      previewModal.slots,
      previewModal.studyPlanId,
    );
  };

  const handleSaveEditSlot = () => {
    if (!editSlotForm.start_time) {
      toast.error('Оберіть час початку');
      return;
    }
    const originalSlot = previewModal.slots[editSlotModal.slotIndex];
    const duration = computeSlotDuration(originalSlot);
    const newEndTime = addDuration(editSlotForm.start_time, duration);
    const newVehicle = editSlotForm.vehicle_id
      ? slotParams.vehicles.find((v) => v.id === editSlotForm.vehicle_id) || originalSlot.vehicle
      : null;
    const newInstructor = editSlotForm.instructor_id
      ? slotParams.instructors.find((i) => i.id === editSlotForm.instructor_id) || originalSlot.instructor
      : null;
    const updatedSlot = {
      ...originalSlot,
      date: editSlotForm.date,
      start_time: editSlotForm.start_time,
      end_time: newEndTime,
      vehicle: newVehicle,
      instructor: newInstructor,
    };
    setPreviewModal((prev) => ({
      ...prev,
      slots: prev.slots.map((s, i) => (i === editSlotModal.slotIndex ? updatedSlot : s)),
    }));
    setEditSlotModal({ open: false, slotIndex: -1 });
  };

  const instructorOptions = genInstructors.map((i) => ({
    value: i.id,
    label: [i.last_name, i.first_name, i.patronymic].filter(Boolean).join(' '),
  }));
  const selectedInstructor = genForm.instructor_id
    ? instructorOptions.find((o) => o.value === genForm.instructor_id) || null
    : null;

  return (
    <div className="h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 overflow-hidden flex flex-col max-w-6xl mx-auto w-full px-6 py-8 min-h-0">
        <h1 className="text-2xl font-bold text-slate-800 mb-6 shrink-0">Студенти</h1>

        {/* ── Filters ── */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-4 shrink-0">
          <div className="flex flex-wrap gap-3 items-end">
            <div className="flex flex-col gap-1 min-w-[200px] flex-1">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Пошук</label>
              <input
                type="text"
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10"
                placeholder="Ім'я або email…"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
              />
            </div>

            <div className="flex flex-col gap-1 min-w-[180px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">
                Категорія / Трансмісія
              </label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={catTransFilter}
                onChange={(e) => { setCatTransFilter(e.target.value); setPage(1); }}
              >
                <option value="">Всі</option>
                {catTransOptions.map((ct) => (
                  <option
                    key={`${ct.category_id}_${ct.transmission_id}`}
                    value={`${ct.category_id}_${ct.transmission_id}`}
                  >
                    {ct.category_transmission_name}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-1 min-w-[130px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Сортувати за</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={sortBy}
                onChange={(e) => { setSortBy(e.target.value); setPage(1); }}
              >
                {SORT_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-1 min-w-[110px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Порядок</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={sortOrder}
                onChange={(e) => { setSortOrder(e.target.value); setPage(1); }}
              >
                <option value="asc">За зростанням</option>
                <option value="desc">За спаданням</option>
              </select>
            </div>

            <div className="flex flex-col gap-1 min-w-[90px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Розмір сторінки</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={pageSize}
                onChange={(e) => { setPageSize(Number(e.target.value)); setPage(1); }}
              >
                {PAGE_SIZES.map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-2 justify-end pb-0.5">
              <label className="flex items-center gap-2 text-sm text-slate-700 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={isStudying}
                  onChange={(e) => { setIsStudying(e.target.checked); setPage(1); }}
                  className="w-4 h-4 rounded accent-blue-700"
                />
                Навчаються зараз
              </label>
              <label className="flex items-center gap-2 text-sm text-slate-700 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={onlyWithoutSchedule}
                  onChange={(e) => { setOnlyWithoutSchedule(e.target.checked); setPage(1); }}
                  className="w-4 h-4 rounded accent-blue-700"
                />
                Тільки без розкладу
              </label>
            </div>
          </div>
        </div>

        {/* ── Table ── */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden mb-4 flex-1 flex flex-col min-h-0">
          {loading ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Завантаження…</div>
          ) : students.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">
              Студентів не знайдено
            </div>
          ) : (
            <div className="overflow-y-auto flex-1">
            <table className="w-full text-sm">
              <thead className="sticky top-0 z-10">
                <tr className="bg-slate-50 border-b border-slate-200">
                  <th className="px-4 py-3 text-left font-semibold text-slate-600">Email</th>
                  <th className="px-4 py-3 text-left font-semibold text-slate-600">ПІБ</th>
                  <th className="px-4 py-3 text-left font-semibold text-slate-600">Дата народження</th>
                  <th className="px-4 py-3 text-center font-semibold text-slate-600">Верифіковано</th>
                  <th className="px-4 py-3 text-center font-semibold text-slate-600">Потрібен розклад</th>
                  <th className="px-4 py-3 text-center font-semibold text-slate-600">Деталі</th>
                </tr>
              </thead>
              <tbody>
                {students.map((s, i) => (
                  <tr
                    key={s.student_id}
                    className={
                      'border-b border-slate-100 last:border-0 ' +
                      (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')
                    }
                  >
                    <td className="px-4 py-3 text-slate-700">{s.email}</td>
                    <td className="px-4 py-3 text-slate-700">
                      {[s.last_name, s.first_name, s.patronymic].filter(Boolean).join(' ')}
                    </td>
                    <td className="px-4 py-3 text-slate-600">{s.birthday}</td>
                    <td className="px-4 py-3 text-center">
                      {s.is_email_verified ? (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-100 text-green-700 text-xs font-medium">
                          <CheckIcon sx={{ fontSize: 12 }} /> Підтверджено
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-red-100 text-red-600 text-xs font-medium">
                          <CloseIcon sx={{ fontSize: 12 }} /> Не підтверджено
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-center">
                      {s.needs_practice ? (
                        <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-amber-100 text-amber-700 text-xs font-medium">
                          Так
                        </span>
                      ) : (
                        <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-slate-100 text-slate-500 text-xs font-medium">
                          Ні
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-center">
                      <button
                        onClick={() => handleOpenInfo(s)}
                        className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-blue-50 text-blue-700 text-xs font-medium hover:bg-blue-100 transition"
                      >
                        <InfoOutlinedIcon sx={{ fontSize: 14 }} /> Інфо
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            </div>
          )}
        </div>

        {/* ── Pagination ── */}
        <div className="flex items-center justify-center gap-4 shrink-0">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page <= 1}
            className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 bg-white hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
          >
            ← Назад
          </button>
          <span className="text-sm text-slate-600">
            Сторінка <span className="font-semibold text-slate-800">{page}</span> з{' '}
            <span className="font-semibold text-slate-800">{totalPages}</span>
          </span>
          <button
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            disabled={page >= totalPages}
            className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 bg-white hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
          >
            Вперед →
          </button>
        </div>
      </main>

      {/* ════════════════════════════════════════
          Info Modal
      ════════════════════════════════════════ */}
      {infoModal.open && infoModal.student && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Деталі студента</h2>
              <button
                onClick={() => setInfoModal({ open: false, student: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-4 space-y-5">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">Email</p>
                  <p className="text-sm text-slate-800 break-all">{infoModal.student.email}</p>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">Дата народження</p>
                  <p className="text-sm text-slate-800">{infoModal.student.birthday}</p>
                </div>
                <div className="col-span-2">
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">ПІБ</p>
                  <p className="text-sm text-slate-800">
                    {[
                      infoModal.student.last_name,
                      infoModal.student.first_name,
                      infoModal.student.patronymic,
                    ]
                      .filter(Boolean)
                      .join(' ')}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">
                    Email підтверджено
                  </p>
                  {infoModal.student.is_email_verified ? (
                    <span className="inline-flex items-center gap-1 text-sm text-green-700">
                      <CheckIcon sx={{ fontSize: 16 }} /> Так
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 text-sm text-red-500">
                      <CloseIcon sx={{ fontSize: 16 }} /> Ні
                    </span>
                  )}
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">
                    Потрібен розклад практики
                  </p>
                  <p className={`text-sm font-medium ${infoModal.student.needs_practice ? 'text-amber-600' : 'text-green-700'}`}>
                    {infoModal.student.needs_practice ? 'Так' : 'Ні'}
                  </p>
                </div>
              </div>

              <div>
                <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-2">
                  Навчальні плани
                </p>
                {(infoModal.student.study_plans || []).length === 0 ? (
                  <p className="text-sm text-slate-400 italic">Навчальних планів немає</p>
                ) : (
                  <div className="space-y-3">
                    {infoModal.student.study_plans.map((plan) => (
                      <div
                        key={plan.id}
                        className="border border-slate-200 rounded-lg p-3 bg-slate-50/50"
                      >
                        <div className="flex items-start justify-between gap-3">
                          <div className="space-y-1 text-sm text-slate-700 flex-1">
                            <p>
                              <span className="font-medium">Група:</span> {plan.group_name}
                            </p>
                            <p>
                              <span className="font-medium">Категорія:</span>{' '}
                              {plan.category_transmission_name}
                            </p>
                            <div className="flex flex-wrap gap-2 mt-1.5">
                              <span
                                className={`inline-flex items-center text-xs px-2 py-0.5 rounded-full font-medium ${
                                  plan.passed_theory
                                    ? 'bg-green-100 text-green-700'
                                    : 'bg-slate-100 text-slate-500'
                                }`}
                              >
                                Теорія: {plan.passed_theory ? 'Здано' : 'Не здано'}
                              </span>
                              <span
                                className={`inline-flex items-center text-xs px-2 py-0.5 rounded-full font-medium ${
                                  plan.passed_practice
                                    ? 'bg-green-100 text-green-700'
                                    : 'bg-slate-100 text-slate-500'
                                }`}
                              >
                                Практика: {plan.passed_practice ? 'Здано' : 'Не здано'}
                              </span>
                            </div>
                          </div>
                          <div className="flex flex-col gap-2 shrink-0">
                            <button
                              onClick={() => handleOpenEditPlan(plan)}
                              className="inline-flex items-center gap-1 px-2.5 py-1 bg-blue-50 text-blue-700 text-xs font-medium rounded-lg hover:bg-blue-100 transition"
                            >
                              <EditIcon sx={{ fontSize: 13 }} /> Редагувати план
                            </button>
                            {!plan.has_practice_schedule && plan.passed_theory && !plan.passed_practice && (
                              <button
                                onClick={() => handleOpenGenModal(plan)}
                                className="inline-flex items-center gap-1 px-2.5 py-1 bg-emerald-50 text-emerald-700 text-xs font-medium rounded-lg hover:bg-emerald-100 transition"
                              >
                                <CalendarMonthIcon sx={{ fontSize: 13 }} /> Згенерувати
                              </button>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end shrink-0">
              <button
                onClick={() => setInfoModal({ open: false, student: null })}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-medium hover:bg-blue-800 transition"
              >
                Закрити
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ════════════════════════════════════════
          Edit Study Plan Modal
      ════════════════════════════════════════ */}
      {editPlanModal.open && editPlanModal.plan && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Редагувати навчальний план</h2>
              <button
                onClick={() => setEditPlanModal({ open: false, plan: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="px-6 py-5 space-y-5">
              <p className="text-sm text-slate-500">
                {editPlanModal.plan.category_transmission_name} &mdash; {editPlanModal.plan.group_name}
              </p>

              <div>
                <label
                  className={`flex items-center gap-3 ${
                    editPlanForm.passed_theory ? 'cursor-default' : 'cursor-pointer'
                  }`}
                >
                  <input
                    type="checkbox"
                    checked={editPlanForm.passed_theory}
                    disabled={editPlanForm.passed_theory}
                    onChange={() => handlePlanCheckbox('passed_theory')}
                    className="w-4 h-4 accent-blue-700"
                  />
                  <span className="text-sm font-medium text-slate-700">Теорія здана</span>
                  {editPlanForm.passed_theory && (
                    <span className="text-xs text-slate-400 ml-1">(заблоковано)</span>
                  )}
                </label>
              </div>

              <div>
                <label
                  className={`flex items-center gap-3 ${
                    editPlanForm.passed_practice || !editPlanForm.passed_theory
                      ? 'cursor-default opacity-60'
                      : 'cursor-pointer'
                  }`}
                >
                  <input
                    type="checkbox"
                    checked={editPlanForm.passed_practice}
                    disabled={editPlanForm.passed_practice || !editPlanForm.passed_theory}
                    onChange={() => handlePlanCheckbox('passed_practice')}
                    className="w-4 h-4 accent-blue-700"
                  />
                  <span className="text-sm font-medium text-slate-700">Практика здана</span>
                  {editPlanForm.passed_practice && (
                    <span className="text-xs text-slate-400 ml-1">(заблоковано)</span>
                  )}
                  {!editPlanForm.passed_theory && !editPlanForm.passed_practice && (
                    <span className="text-xs text-slate-400 ml-1">(потрібна теорія)</span>
                  )}
                </label>
              </div>
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setEditPlanModal({ open: false, plan: null })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleSaveEditPlan}
                disabled={editPlanLoading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {editPlanLoading ? 'Збереження…' : 'Зберегти'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ════════════════════════════════════════
          Confirm Plan Change Modal
      ════════════════════════════════════════ */}
      {confirmChange && (
        <div className="fixed inset-0 z-[70] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-xs p-6">
            <h3 className="text-base font-bold text-slate-800 mb-2">Підтвердити зміну</h3>
            <p className="text-sm text-slate-600 mb-5">
              Ви впевнені, що хочете відзначити{' '}
              <span className="font-semibold">
                {confirmChange.field === 'passed_theory' ? 'теорію' : 'практику'}
              </span>{' '}
              як здану? Цю дію не можна скасувати.
            </p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setConfirmChange(null)}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleConfirmPlanChange}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition"
              >
                Підтвердити
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ════════════════════════════════════════
          Generate Schedule Modal
      ════════════════════════════════════════ */}
      {genModal.open && genModal.studyPlan && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Генерувати розклад практики</h2>
              <button
                onClick={() => setGenModal({ open: false, studyPlan: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
              <p className="text-sm text-slate-500">{genModal.studyPlan.category_transmission_name}</p>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Дата початку</label>
                <input
                  type="date"
                  className={inputCls}
                  value={genForm.start_date}
                  min={getTomorrow()}
                  onChange={(e) =>
                    setGenForm((f) => ({ ...f, start_date: e.target.value, end_date: '' }))
                  }
                />
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Дата закінчення</label>
                <input
                  type="date"
                  className={inputCls}
                  value={genForm.end_date}
                  min={genForm.start_date || getTomorrow()}
                  onChange={(e) => setGenForm((f) => ({ ...f, end_date: e.target.value }))}
                />
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Занять на день</label>
                <select
                  className={inputCls}
                  value={genForm.schedules_per_day}
                  onChange={(e) =>
                    setGenForm((f) => ({ ...f, schedules_per_day: Number(e.target.value) }))
                  }
                >
                  {[1, 2, 3, 4].map((n) => (
                    <option key={n} value={n}>{n}</option>
                  ))}
                </select>
              </div>

              <label className="flex items-center gap-3 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={genForm.include_weekends}
                  onChange={(e) => setGenForm((f) => ({ ...f, include_weekends: e.target.checked }))}
                  className="w-4 h-4 accent-blue-700"
                />
                <span className="text-sm font-medium text-slate-700">Включати вихідні</span>
              </label>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Інструктор</label>
                <Select
                  options={instructorOptions}
                  value={selectedInstructor}
                  onChange={(opt) =>
                    setGenForm((f) => ({ ...f, instructor_id: opt ? opt.value : null }))
                  }
                  isLoading={genInstructorsLoading}
                  isClearable
                  placeholder="Пошук інструктора…"
                  noOptionsMessage={() =>
                    genInstructorsLoading ? 'Завантаження…' : 'Інструкторів не знайдено'
                  }
                  styles={selectStyles}
                  menuPortalTarget={document.body}
                  menuPosition="fixed"
                />
              </div>
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setGenModal({ open: false, studyPlan: null })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleGenerate}
                disabled={genLoading}
                className="px-4 py-2 bg-emerald-600 text-white rounded-lg text-sm font-semibold hover:bg-emerald-700 transition disabled:opacity-50"
              >
                {genLoading ? 'Генерація…' : 'Згенерувати'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ════════════════════════════════════════
          Generated Schedule Preview Modal
      ════════════════════════════════════════ */}
      {previewModal.open && (
        <div className="fixed inset-0 z-[70] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-xl max-h-[80vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">
                Згенерований розклад{' '}
                <span className="text-slate-400 text-base font-normal">
                  ({previewModal.slots.length} слотів)
                </span>
              </h2>
              <button
                onClick={() => setPreviewModal({ open: false, studyPlanId: null, slots: [] })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-4 py-3 space-y-2">
              {previewModal.slots.map((slot, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between gap-3 border border-slate-200 rounded-lg px-3 py-2.5 bg-slate-50/50"
                >
                  <div className="text-sm text-slate-700 min-w-0">
                    <span className="font-medium">{slot.date}</span>
                    <span className="text-slate-400 mx-1.5">·</span>
                    <span>
                      {slot.start_time?.substring(0, 5)}–{slot.end_time?.substring(0, 5)}
                    </span>
                    {slot.vehicle && (
                      <span className="ml-2 text-xs text-slate-500">
                        {slot.vehicle.brand} {slot.vehicle.model}
                      </span>
                    )}
                    {slot.instructor && (
                      <span className="ml-2 text-xs text-slate-500">
                        {slot.instructor.last_name} {slot.instructor.first_name?.charAt(0)}.
                      </span>
                    )}
                  </div>
                  <button
                    onClick={() => handleOpenEditSlot(i)}
                    className="shrink-0 inline-flex items-center gap-1 px-2.5 py-1 bg-blue-50 text-blue-700 text-xs font-medium rounded-lg hover:bg-blue-100 transition"
                  >
                    <EditIcon sx={{ fontSize: 13 }} /> Редагувати
                  </button>
                </div>
              ))}
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setPreviewModal({ open: false, studyPlanId: null, slots: [] })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleConfirmSchedule}
                disabled={confirmScheduleLoading}
                className="px-4 py-2 bg-emerald-600 text-white rounded-lg text-sm font-semibold hover:bg-emerald-700 transition disabled:opacity-50"
              >
                {confirmScheduleLoading ? 'Збереження…' : 'Підтвердити та зберегти'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ════════════════════════════════════════
          Edit Generated Slot Modal
      ════════════════════════════════════════ */}
      {editSlotModal.open && (
        <div className="fixed inset-0 z-[80] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Редагувати слот</h2>
              <button
                onClick={() => setEditSlotModal({ open: false, slotIndex: -1 })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Дата</label>
                <input
                  type="date"
                  className={inputCls}
                  value={editSlotForm.date}
                  onChange={(e) =>
                    handleSlotFieldChange('date', e.target.value, [
                      'start_time',
                      'vehicle_id',
                      'instructor_id',
                    ])
                  }
                />
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Час початку</label>
                {slotParamsLoading ? (
                  <div className="h-9 flex items-center gap-2">
                    <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                    <span className="text-xs text-slate-400">Завантаження варіантів…</span>
                  </div>
                ) : (
                  <select
                    className={inputCls}
                    value={editSlotForm.start_time ?? ''}
                    onChange={(e) =>
                      handleSlotFieldChange('start_time', e.target.value || null, null)
                    }
                  >
                    <option value="">— Оберіть час —</option>
                    {slotParams.start_times.map((t) => (
                      <option key={t} value={t}>{t.substring(0, 5)}</option>
                    ))}
                  </select>
                )}
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Транспортний засіб</label>
                {slotParamsLoading ? (
                  <div className="h-9 flex items-center gap-2">
                    <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                    <span className="text-xs text-slate-400">Завантаження варіантів…</span>
                  </div>
                ) : (
                  <select
                    className={inputCls}
                    value={editSlotForm.vehicle_id ?? ''}
                    onChange={(e) =>
                      handleSlotFieldChange(
                        'vehicle_id',
                        e.target.value ? Number(e.target.value) : null,
                        null,
                      )
                    }
                  >
                    <option value="">— Немає —</option>
                    {slotParams.vehicles.map((v) => (
                      <option key={v.id} value={v.id}>
                        {v.brand} {v.model} / {v.license_plate}
                      </option>
                    ))}
                  </select>
                )}
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Інструктор</label>
                {slotParamsLoading ? (
                  <div className="h-9 flex items-center gap-2">
                    <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                    <span className="text-xs text-slate-400">Завантаження варіантів…</span>
                  </div>
                ) : (
                  <select
                    className={inputCls}
                    value={editSlotForm.instructor_id ?? ''}
                    onChange={(e) =>
                      handleSlotFieldChange(
                        'instructor_id',
                        e.target.value ? Number(e.target.value) : null,
                        null,
                      )
                    }
                  >
                    <option value="">— Немає —</option>
                    {slotParams.instructors.map((ins) => (
                      <option key={ins.id} value={ins.id}>
                        {[ins.last_name, ins.first_name, ins.patronymic].filter(Boolean).join(' ')}
                      </option>
                    ))}
                  </select>
                )}
              </div>
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setEditSlotModal({ open: false, slotIndex: -1 })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleSaveEditSlot}
                disabled={slotParamsLoading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                Застосувати
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
