import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import EditIcon from '@mui/icons-material/Edit';
import CalendarMonthIcon from '@mui/icons-material/CalendarMonth';
import CloseIcon from '@mui/icons-material/Close';
import AddIcon from '@mui/icons-material/Add';
import {
  getGroups,
  getGroupDetails,
  createGroup,
  updateGroup,
  generateGroupSchedule,
  confirmGroupSchedule,
  fetchGroupSlotParams,
  getInstructorsByCategory,
  getCategoriesAll,
  getCategoriesActive,
  getTransmissionsActive,
  getCategoryTransmissionsActive,
} from '../api/groups';
import { getAllGroups } from '../api/entities';
import { addDuration, formatDuration } from '../components/schedule/scheduleUtils';

const STATUS_ORDER = ['created', 'studying', 'finished'];
const STATUS_LABELS = { created: 'Створено', studying: 'Навчається', finished: 'Завершено' };
const PAGE_SIZES = [25, 50, 100];
const STUDY_STATUS_OPTIONS = [
  { value: '', label: 'Всі статуси' },
  { value: 'created', label: 'Створено' },
  { value: 'studying', label: 'Навчається' },
  { value: 'finished', label: 'Завершено' },
];

function fieldCls(hasError) {
  return (
    'px-3 py-2 border rounded-lg text-sm outline-none transition w-full bg-white ' +
    (hasError
      ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

const inputCls =
  'px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white w-full';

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

function StatusBadge({ status }) {
  const styles = {
    created: 'bg-slate-100 text-slate-600',
    studying: 'bg-blue-100 text-blue-700',
    finished: 'bg-green-100 text-green-700',
  };
  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
        styles[status] || 'bg-slate-100 text-slate-500'
      }`}
    >
      {STATUS_LABELS[status] || status}
    </span>
  );
}

export default function AdminGroupsPage() {
  // ── Filters ──
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [studyStatusFilter, setStudyStatusFilter] = useState('');
  const [onlyWithoutSchedule, setOnlyWithoutSchedule] = useState(false);
  const [sortOrder, setSortOrder] = useState('asc');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  // ── Table data ──
  const [groups, setGroups] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);
  const [categoryOptions, setCategoryOptions] = useState([]);

  // ── Info modal ──
  const [infoModal, setInfoModal] = useState({ open: false, group: null });

  // ── Edit modal ──
  const [editModal, setEditModal] = useState({ open: false, group: null, categoryId: null });
  const [editForm, setEditForm] = useState({ name: '', instructor_id: null, study_status: '', max_students: '' });
  const [editInstructors, setEditInstructors] = useState([]);
  const [editInstructorsLoading, setEditInstructorsLoading] = useState(false);
  const [editLoading, setEditLoading] = useState(false);
  const [pendingStatus, setPendingStatus] = useState(null);

  // ── Create modal ──
  const [createModal, setCreateModal] = useState({ open: false });
  const [createForm, setCreateForm] = useState({
    name: '',
    category_id: '',
    transmission_ids: [],
    instructor_id: null,
    max_students: '',
  });
  const [createActiveCategories, setCreateActiveCategories] = useState([]);
  const [createAllTransmissions, setCreateAllTransmissions] = useState([]);
  const [createActiveCatTrans, setCreateActiveCatTrans] = useState([]);
  const [createInstructors, setCreateInstructors] = useState([]);
  const [createDataLoading, setCreateDataLoading] = useState(false);
  const [createInstructorsLoading, setCreateInstructorsLoading] = useState(false);
  const [createLoading, setCreateLoading] = useState(false);
  const [createErrors, setCreateErrors] = useState({ name: '', category: '', transmissions: '', instructor: '', max_students: '' });
  const [editErrors, setEditErrors] = useState({ name: '', max_students: '' });

  // ── Generate schedule modal ──
  const [genModal, setGenModal] = useState({ open: false, group: null });
  const [genForm, setGenForm] = useState({
    start_date: '',
    end_date: '',
    schedules_per_day: 1,
    include_weekends: false,
  });
  const [genLoading, setGenLoading] = useState(false);

  // ── Preview modal ──
  const [previewModal, setPreviewModal] = useState({ open: false, groupId: null, slots: [] });
  const [confirmScheduleLoading, setConfirmScheduleLoading] = useState(false);

  // ── Edit slot modal ──
  const [editSlotModal, setEditSlotModal] = useState({ open: false, slotIndex: -1 });
  const [editSlotForm, setEditSlotForm] = useState({
    date: '',
    start_time: null,
    cabinet_id: null,
    instructor_id: null,
  });
  const [slotParams, setSlotParams] = useState({ start_times: [], cabinets: [], instructors: [] });
  const [slotParamsLoading, setSlotParamsLoading] = useState(false);

  useEffect(() => {
    getCategoriesAll()
      .then(({ data }) => setCategoryOptions(Array.isArray(data) ? data : []))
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
      sort_order: sortOrder,
      page_size: pageSize,
      page_number: page,
      only_without_schedule: onlyWithoutSchedule,
    };
    if (search.trim()) params.search = search.trim();
    if (categoryFilter) params.category_id = Number(categoryFilter);
    if (studyStatusFilter) params.study_status = studyStatusFilter;

    (async () => {
      setLoading(true);
      try {
        const { data } = await getGroups(params);
        if (cancelled) return;
        setGroups(data.groups || []);
        setTotal(data.total_groups || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити групи');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [search, categoryFilter, studyStatusFilter, onlyWithoutSchedule, sortOrder, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  // ── Info modal ──
  const handleOpenInfo = async (group) => {
    try {
      const { data } = await getGroupDetails(group.id);
      setInfoModal({ open: true, group: data });
    } catch {
      toast.error('Не вдалося завантажити деталі групи');
    }
  };

  // ── Edit modal ──
  const handleOpenEditModal = async (group) => {
    const catOpt = categoryOptions.find((c) => c.name === group.category_name);
    const categoryId = catOpt?.id ?? null;

    setEditForm({ name: group.name, instructor_id: null, study_status: group.study_status, max_students: group.max_students ?? '' });
    setEditInstructors([]);
    setEditErrors({ name: '', max_students: '' });
    setPendingStatus(null);
    setEditModal({ open: true, group, categoryId });

    if (categoryId) {
      setEditInstructorsLoading(true);
      try {
        const [instructorsRes, allGroupsRes] = await Promise.all([
          getInstructorsByCategory(categoryId),
          getAllGroups(),
        ]);
        const instructors = Array.isArray(instructorsRes.data) ? instructorsRes.data : [];
        const allGroupsList = Array.isArray(allGroupsRes.data) ? allGroupsRes.data : [];
        const fullGroup = allGroupsList.find((g) => g.id === group.id);
        setEditInstructors(instructors);
        setEditForm((f) => ({ ...f, instructor_id: fullGroup?.instructor_id ?? null }));
      } catch {
        toast.error('Не вдалося завантажити дані інструктора');
      } finally {
        setEditInstructorsLoading(false);
      }
    }
  };

  const handleStatusChange = (newStatus) => {
    const origIdx = STATUS_ORDER.indexOf(editModal.group?.study_status);
    const newIdx = STATUS_ORDER.indexOf(newStatus);
    if (newIdx > origIdx) {
      setPendingStatus(newStatus);
    } else {
      setEditForm((f) => ({ ...f, study_status: newStatus }));
    }
  };

  const handleConfirmStatusChange = () => {
    setEditForm((f) => ({ ...f, study_status: pendingStatus }));
    setPendingStatus(null);
  };

  const handleSaveEdit = async () => {
    const name = editForm.name.trim();
    const errs = {
      name: !name
        ? "Назва групи обов'язкова"
        : name.length > 50
        ? 'Назва групи не може перевищувати 50 символів'
        : '',
      max_students: '',
    };
    if (editModal.group.study_status === 'created') {
      const maxVal = parseInt(editForm.max_students, 10);
      const currentCount = editModal.group.current_students_count ?? 0;
      if (!editForm.max_students || isNaN(maxVal)) {
        errs.max_students = "Максимальна кількість студентів обов'язкова";
      } else if (maxVal < 1) {
        errs.max_students = 'Мінімальне значення — 1';
      } else if (maxVal < currentCount) {
        errs.max_students = `Не може бути меншим за поточну кількість студентів (${currentCount})`;
      }
    }
    setEditErrors(errs);
    if (Object.values(errs).some(Boolean)) return;
    setEditLoading(true);
    try {
      const payload = {
        name: editForm.name.trim(),
        instructor_id: editForm.instructor_id,
        study_status: editForm.study_status,
      };
      if (editModal.group.study_status === 'created') {
        payload.max_students = parseInt(editForm.max_students, 10);
      }
      await updateGroup(editModal.group.id, payload);
      toast.success('Групу оновлено');
      setEditModal({ open: false, group: null, categoryId: null });
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor shows toast
    } finally {
      setEditLoading(false);
    }
  };

  // ── Create modal ──
  const handleOpenCreateModal = async () => {
    setCreateForm({ name: '', category_id: '', transmission_ids: [], instructor_id: null, max_students: '' });
    setCreateErrors({ name: '', category: '', transmissions: '', instructor: '', max_students: '' });
    setCreateActiveCategories([]);
    setCreateAllTransmissions([]);
    setCreateActiveCatTrans([]);
    setCreateInstructors([]);
    setCreateModal({ open: true });

    setCreateDataLoading(true);
    try {
      const [catsRes, transRes, catTransRes] = await Promise.all([
        getCategoriesActive(),
        getTransmissionsActive(),
        getCategoryTransmissionsActive(),
      ]);
      setCreateActiveCategories(Array.isArray(catsRes.data) ? catsRes.data : []);
      setCreateAllTransmissions(Array.isArray(transRes.data) ? transRes.data : []);
      setCreateActiveCatTrans(Array.isArray(catTransRes.data) ? catTransRes.data : []);
    } catch {
      toast.error('Не вдалося завантажити дані форми');
    } finally {
      setCreateDataLoading(false);
    }
  };

  const handleCreateCategoryChange = async (categoryId) => {
    setCreateForm((f) => ({ ...f, category_id: categoryId, transmission_ids: [], instructor_id: null }));
    setCreateInstructors([]);
    if (!categoryId) return;

    setCreateInstructorsLoading(true);
    try {
      const { data } = await getInstructorsByCategory(Number(categoryId));
      setCreateInstructors(Array.isArray(data) ? data : []);
    } catch {
      toast.error('Не вдалося завантажити інструкторів');
    } finally {
      setCreateInstructorsLoading(false);
    }
  };

  const handleToggleTransmission = (transId) => {
    setCreateForm((f) => ({
      ...f,
      transmission_ids: f.transmission_ids.includes(transId)
        ? f.transmission_ids.filter((id) => id !== transId)
        : [...f.transmission_ids, transId],
    }));
  };

  const handleCreateGroup = async () => {
    const name = createForm.name.trim();
    const maxStudentsVal = parseInt(createForm.max_students, 10);
    const errs = {
      name: !name
        ? "Назва групи обов'язкова"
        : name.length > 50
        ? 'Назва групи не може перевищувати 50 символів'
        : '',
      category: createForm.category_id ? '' : "Категорія обов'язкова",
      transmissions:
        createForm.category_id && createForm.transmission_ids.length === 0
          ? 'Оберіть хоча б одну трансмісію'
          : '',
      instructor:
        createForm.category_id && !createForm.instructor_id ? "Інструктор обов'язковий" : '',
      max_students: !createForm.max_students || isNaN(maxStudentsVal)
        ? "Максимальна кількість студентів обов'язкова"
        : maxStudentsVal < 1
        ? 'Мінімальне значення — 1'
        : '',
    };
    setCreateErrors(errs);
    if (Object.values(errs).some(Boolean)) return;

    setCreateLoading(true);
    try {
      await createGroup({
        name,
        category_id: Number(createForm.category_id),
        transmission_ids: createForm.transmission_ids,
        instructor_id: createForm.instructor_id,
        max_students: maxStudentsVal,
      });
      toast.success('Групу створено');
      setCreateModal({ open: false });
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor shows toast
    } finally {
      setCreateLoading(false);
    }
  };

  const validTransmissionIds = createActiveCatTrans
    .filter((ct) => ct.category_id === Number(createForm.category_id))
    .map((ct) => ct.transmission_id);
  const createTransmissionOptions = createAllTransmissions.filter((t) =>
    validTransmissionIds.includes(t.id),
  );

  // ── Generate schedule ──
  const handleOpenGenModal = (group) => {
    setGenForm({ start_date: getTomorrow(), end_date: '', schedules_per_day: 1, include_weekends: false });
    setGenModal({ open: true, group });
  };

  const handleGenerate = async () => {
    if (!genForm.start_date) { toast.error('Дата початку обов\'язкова'); return; }
    if (!genForm.end_date) { toast.error('Дата закінчення обов\'язкова'); return; }
    if (genForm.end_date <= genForm.start_date) { toast.error('Дата закінчення має бути після дати початку'); return; }
    setGenLoading(true);
    try {
      const { data } = await generateGroupSchedule({
        group_id: genModal.group.id,
        start_date: genForm.start_date,
        end_date: genForm.end_date,
        schedules_per_day: genForm.schedules_per_day,
        include_weekends: genForm.include_weekends,
      });
      const slots = Array.isArray(data) ? data : [];
      if (slots.length === 0) { toast.warn('За вказаними параметрами не вдалося згенерувати жодного слоту'); return; }
      setPreviewModal({ open: true, groupId: genModal.group.id, slots });
      setGenModal({ open: false, group: null });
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
      cabinet_id: s.cabinet?.id ?? null,
      instructor_id: s.instructor?.id ?? null,
    }));
    setConfirmScheduleLoading(true);
    try {
      await confirmGroupSchedule(previewModal.groupId, slotsPayload);
      toast.success('Розклад групи збережено');
      setPreviewModal({ open: false, groupId: null, slots: [] });
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor shows toast
    } finally {
      setConfirmScheduleLoading(false);
    }
  };

  // ── Edit generated slot ──
  const fetchSlotParams = async (form, slotIndex, currentSlots, groupId) => {
    const otherSchedules = currentSlots
      .filter((_, i) => i !== slotIndex)
      .map((s) => ({
        date: s.date,
        start_time: s.start_time,
        end_time: s.end_time,
        cabinet_id: s.cabinet?.id ?? null,
        instructor_id: s.instructor?.id ?? null,
      }));
    setSlotParamsLoading(true);
    try {
      const { data } = await fetchGroupSlotParams(groupId, {
        date: form.date,
        start_time: form.start_time || null,
        cabinet_id: form.cabinet_id ?? null,
        instructor_id: form.instructor_id ?? null,
        other_schedules: otherSchedules,
      });
      const newCabinets = data.cabinets || [];
      const newInstructors = data.instructors || [];
      setSlotParams({
        start_times: data.start_times || [],
        cabinets: newCabinets,
        instructors: newInstructors,
      });
      setEditSlotForm((prev) => ({
        ...prev,
        cabinet_id: newCabinets.some((c) => c.id === prev.cabinet_id) ? prev.cabinet_id : null,
        instructor_id: newInstructors.some((i) => i.id === prev.instructor_id)
          ? prev.instructor_id
          : null,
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
      cabinet_id: slot.cabinet?.id ?? null,
      instructor_id: slot.instructor?.id ?? null,
    };
    setEditSlotForm(form);
    setSlotParams({ start_times: [], cabinets: [], instructors: [] });
    setEditSlotModal({ open: true, slotIndex });
    fetchSlotParams(form, slotIndex, previewModal.slots, previewModal.groupId);
  };

  const handleSlotFieldChange = (field, value, resetFields) => {
    const newForm = { ...editSlotForm, [field]: value };
    if (resetFields) resetFields.forEach((f) => { newForm[f] = null; });
    setEditSlotForm(newForm);
    fetchSlotParams(newForm, editSlotModal.slotIndex, previewModal.slots, previewModal.groupId);
  };

  const handleSaveEditSlot = () => {
    if (!editSlotForm.start_time) { toast.error('Оберіть час початку'); return; }
    const originalSlot = previewModal.slots[editSlotModal.slotIndex];
    const duration = computeSlotDuration(originalSlot);
    const newEndTime = addDuration(editSlotForm.start_time, duration);
    const newCabinet = editSlotForm.cabinet_id
      ? slotParams.cabinets.find((c) => c.id === editSlotForm.cabinet_id) || originalSlot.cabinet
      : null;
    const newInstructor = editSlotForm.instructor_id
      ? slotParams.instructors.find((i) => i.id === editSlotForm.instructor_id) ||
        originalSlot.instructor
      : null;
    const updatedSlot = {
      ...originalSlot,
      date: editSlotForm.date,
      start_time: editSlotForm.start_time,
      end_time: newEndTime,
      cabinet: newCabinet,
      instructor: newInstructor,
    };
    setPreviewModal((prev) => ({
      ...prev,
      slots: prev.slots.map((s, i) => (i === editSlotModal.slotIndex ? updatedSlot : s)),
    }));
    setEditSlotModal({ open: false, slotIndex: -1 });
  };

  return (
    <div className="h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 overflow-hidden flex flex-col max-w-6xl mx-auto w-full px-6 py-8 min-h-0">
        <div className="flex items-center justify-between mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Групи</h1>
          <button
            onClick={handleOpenCreateModal}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-700 text-white text-sm font-semibold rounded-lg hover:bg-blue-800 transition"
          >
            <AddIcon sx={{ fontSize: 18 }} /> Створити групу
          </button>
        </div>

        {/* ── Filters ── */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-4 shrink-0">
          <div className="flex flex-wrap gap-3 items-end">
            <div className="flex flex-col gap-1 min-w-[200px] flex-1">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Пошук</label>
              <input
                type="text"
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10"
                placeholder="Назва групи…"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
              />
            </div>

            <div className="flex flex-col gap-1 min-w-[150px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Категорія</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={categoryFilter}
                onChange={(e) => { setCategoryFilter(e.target.value); setPage(1); }}
              >
                <option value="">Всі</option>
                {categoryOptions.map((c) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-1 min-w-[160px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">
                Статус навчання
              </label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={studyStatusFilter}
                onChange={(e) => { setStudyStatusFilter(e.target.value); setPage(1); }}
              >
                {STUDY_STATUS_OPTIONS.map((o) => (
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
          ) : groups.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">
              Групи не знайдено
            </div>
          ) : (
            <div className="overflow-y-auto flex-1">
              <table className="w-full text-sm">
                <thead className="sticky top-0 z-10">
                  <tr className="bg-slate-50 border-b border-slate-200">
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Назва</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Категорія</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Створено</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Статус</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Студенти</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Потрібен розклад</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Дії</th>
                  </tr>
                </thead>
                <tbody>
                  {groups.map((g, i) => (
                    <tr
                      key={g.id}
                      className={
                        'border-b border-slate-100 last:border-0 ' +
                        (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')
                      }
                    >
                      <td className="px-4 py-3 font-medium text-slate-800">{g.name}</td>
                      <td className="px-4 py-3 text-slate-600">{g.category_name}</td>
                      <td className="px-4 py-3 text-slate-600">{g.created_date}</td>
                      <td className="px-4 py-3 text-center">
                        <StatusBadge status={g.study_status} />
                      </td>
                      <td className="px-4 py-3 text-center text-slate-700 text-sm">
                        {g.current_students_count ?? 0}/{g.max_students ?? '—'}
                      </td>
                      <td className="px-4 py-3 text-center">
                        {g.needs_schedule ? (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-amber-100 text-amber-700 text-xs font-medium">
                            Так
                          </span>
                        ) : (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-slate-100 text-slate-500 text-xs font-medium">
                            Ні
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex items-center justify-center gap-2">
                          <button
                            onClick={() => handleOpenInfo(g)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-blue-50 text-blue-700 text-xs font-medium hover:bg-blue-100 transition"
                          >
                            <InfoOutlinedIcon sx={{ fontSize: 14 }} /> Інфо
                          </button>
                          <button
                            onClick={() => handleOpenEditModal(g)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-50 text-slate-700 text-xs font-medium hover:bg-slate-100 transition"
                          >
                            <EditIcon sx={{ fontSize: 14 }} /> Редагувати
                          </button>
                          {g.needs_schedule && (
                            <button
                              onClick={() => handleOpenGenModal(g)}
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 text-xs font-medium hover:bg-emerald-100 transition"
                            >
                              <CalendarMonthIcon sx={{ fontSize: 14 }} /> Розклад
                            </button>
                          )}
                        </div>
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
      {infoModal.open && infoModal.group && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Деталі групи</h2>
              <button
                onClick={() => setInfoModal({ open: false, group: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-4 space-y-5">
              <div className="grid grid-cols-2 gap-3">
                <div className="col-span-2">
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">Назва</p>
                  <p className="text-sm text-slate-800 font-medium">{infoModal.group.name}</p>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">
                    Категорія
                  </p>
                  <p className="text-sm text-slate-800">{infoModal.group.category_name}</p>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">
                    Створено
                  </p>
                  <p className="text-sm text-slate-800">{infoModal.group.created_date}</p>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">
                    Статус
                  </p>
                  <StatusBadge status={infoModal.group.study_status} />
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">
                    Потрібен розклад
                  </p>
                  <p
                    className={`text-sm font-medium ${
                      infoModal.group.needs_schedule ? 'text-amber-600' : 'text-green-700'
                    }`}
                  >
                    {infoModal.group.needs_schedule ? 'Так' : 'Ні'}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">
                    Студенти
                  </p>
                  <p className="text-sm text-slate-800">
                    {infoModal.group.current_students_count ?? 0}/{infoModal.group.max_students ?? '—'}
                  </p>
                </div>
              </div>

              <div>
                <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-2">
                  Параметри теорії
                </p>
                <div className="border border-slate-200 rounded-lg p-3 bg-slate-50/50 grid grid-cols-2 gap-3">
                  <div>
                    <p className="text-xs text-slate-400 mb-0.5">Занять</p>
                    <p className="text-sm font-medium text-slate-800">
                      {infoModal.group.theory_lessons_amount}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-400 mb-0.5">Тривалість</p>
                    <p className="text-sm font-medium text-slate-800">
                      {formatDuration(infoModal.group.theory_lesson_duration)}
                    </p>
                  </div>
                </div>
              </div>

              <div>
                <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-2">
                  Плани практики
                </p>
                {(infoModal.group.practice_studies || []).length === 0 ? (
                  <p className="text-sm text-slate-400 italic">Планів практики немає</p>
                ) : (
                  <div className="space-y-2">
                    {infoModal.group.practice_studies.map((ps) => (
                      <div
                        key={ps.transmission_id}
                        className="border border-slate-200 rounded-lg p-3 bg-slate-50/50"
                      >
                        <p className="text-sm font-medium text-slate-800 mb-2">
                          {ps.transmission_name}
                        </p>
                        <div className="grid grid-cols-2 gap-2">
                          <div>
                            <p className="text-xs text-slate-400 mb-0.5">Занять</p>
                            <p className="text-sm text-slate-700">{ps.practice_lessons_amount}</p>
                          </div>
                          <div>
                            <p className="text-xs text-slate-400 mb-0.5">Тривалість</p>
                            <p className="text-sm text-slate-700">
                              {formatDuration(ps.practice_lesson_duration)}
                            </p>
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
                onClick={() => setInfoModal({ open: false, group: null })}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-medium hover:bg-blue-800 transition"
              >
                Закрити
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ════════════════════════════════════════
          Create Group Modal
      ════════════════════════════════════════ */}
      {createModal.open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-md max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Створити групу</h2>
              <button
                onClick={() => setCreateModal({ open: false })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-5 space-y-4">
              {createDataLoading ? (
                <div className="flex items-center justify-center h-32 gap-2 text-slate-400 text-sm">
                  <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                  Завантаження…
                </div>
              ) : (
                <>
                  {/* Name */}
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">
                      Назва групи
                    </label>
                    <input
                      type="text"
                      className={fieldCls(!!createErrors.name)}
                      maxLength={50}
                      placeholder="Введіть назву групи"
                      value={createForm.name}
                      onChange={(e) => { setCreateForm((f) => ({ ...f, name: e.target.value })); setCreateErrors((er) => ({ ...er, name: '' })); }}
                    />
                    <div className="flex items-center justify-between">
                      <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.name}</p>
                      <p className="text-xs text-slate-400">{createForm.name.length}/50</p>
                    </div>
                  </div>

                  {/* Category */}
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">
                      Категорія
                    </label>
                    <select
                      className={fieldCls(!!createErrors.category)}
                      value={createForm.category_id}
                      onChange={(e) => {
                        handleCreateCategoryChange(e.target.value);
                        setCreateErrors((er) => ({ ...er, category: '', transmissions: '', instructor: '' }));
                      }}
                    >
                      <option value="">— Оберіть категорію —</option>
                      {createActiveCategories.map((c) => (
                        <option key={c.id} value={c.id}>{c.name}</option>
                      ))}
                    </select>
                    <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.category}</p>
                  </div>

                  {/* Transmissions */}
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">
                      Трансмісії
                    </label>
                    {!createForm.category_id ? (
                      <p className="text-xs text-slate-400 italic">Спочатку оберіть категорію</p>
                    ) : createTransmissionOptions.length === 0 ? (
                      <p className="text-xs text-slate-400 italic">
                        Немає активних трансмісій для цієї категорії
                      </p>
                    ) : (
                      <div className={`border rounded-lg p-3 space-y-2 bg-slate-50/50 ${createErrors.transmissions ? 'border-red-400' : 'border-slate-200'}`}>
                        {createTransmissionOptions.map((t) => (
                          <label
                            key={t.id}
                            className="flex items-center gap-3 cursor-pointer select-none"
                          >
                            <input
                              type="checkbox"
                              checked={createForm.transmission_ids.includes(t.id)}
                              onChange={() => { handleToggleTransmission(t.id); setCreateErrors((er) => ({ ...er, transmissions: '' })); }}
                              className="w-4 h-4 accent-blue-700"
                            />
                            <span className="text-sm text-slate-700">{t.name}</span>
                          </label>
                        ))}
                      </div>
                    )}
                    <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.transmissions}</p>
                  </div>

                  {/* Instructor */}
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">
                      Інструктор
                    </label>
                    {!createForm.category_id ? (
                      <p className="text-xs text-slate-400 italic">Спочатку оберіть категорію</p>
                    ) : createInstructorsLoading ? (
                      <div className="h-9 flex items-center gap-2">
                        <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                        <span className="text-xs text-slate-400">Завантаження…</span>
                      </div>
                    ) : (
                      <select
                        className={fieldCls(!!createErrors.instructor)}
                        value={createForm.instructor_id ?? ''}
                        onChange={(e) => {
                          setCreateForm((f) => ({
                            ...f,
                            instructor_id: e.target.value ? Number(e.target.value) : null,
                          }));
                          setCreateErrors((er) => ({ ...er, instructor: '' }));
                        }}
                      >
                        <option value="">— Оберіть інструктора —</option>
                        {createInstructors.map((ins) => (
                          <option key={ins.id} value={ins.id}>
                            {[ins.last_name, ins.first_name, ins.patronymic].filter(Boolean).join(' ')}
                          </option>
                        ))}
                      </select>
                    )}
                    <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.instructor}</p>
                  </div>

                  {/* Max students */}
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">
                      Максимальна кількість студентів
                    </label>
                    <input
                      type="number"
                      min="1"
                      className={fieldCls(!!createErrors.max_students)}
                      placeholder="Введіть максимальну кількість"
                      value={createForm.max_students}
                      onChange={(e) => { setCreateForm((f) => ({ ...f, max_students: e.target.value })); setCreateErrors((er) => ({ ...er, max_students: '' })); }}
                    />
                    <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.max_students}</p>
                  </div>
                </>
              )}
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setCreateModal({ open: false })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleCreateGroup}
                disabled={createLoading || createDataLoading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {createLoading ? 'Створення…' : 'Створити'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ════════════════════════════════════════
          Edit Group Modal
      ════════════════════════════════════════ */}
      {editModal.open && editModal.group && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Редагувати групу</h2>
              <button
                onClick={() => setEditModal({ open: false, group: null, categoryId: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-5 space-y-4">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Назва групи</label>
                <input
                  type="text"
                  className={fieldCls(!!editErrors.name)}
                  value={editForm.name}
                  maxLength={50}
                  onChange={(e) => { setEditForm((f) => ({ ...f, name: e.target.value })); setEditErrors((er) => ({ ...er, name: '' })); }}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.name}</p>
              </div>

              {editModal.group.study_status !== 'finished' && (
                <div className="flex flex-col gap-1">
                  <label className="text-sm font-medium text-slate-700">Інструктор</label>
                  {editInstructorsLoading ? (
                    <div className="h-9 flex items-center gap-2">
                      <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                      <span className="text-xs text-slate-400">Завантаження…</span>
                    </div>
                  ) : (
                    <select
                      className={inputCls}
                      value={editForm.instructor_id ?? ''}
                      onChange={(e) =>
                        setEditForm((f) => ({
                          ...f,
                          instructor_id: e.target.value ? Number(e.target.value) : null,
                        }))
                      }
                    >
                      {editInstructors.map((ins) => (
                        <option key={ins.id} value={ins.id}>
                          {[ins.last_name, ins.first_name, ins.patronymic].filter(Boolean).join(' ')}
                        </option>
                      ))}
                    </select>
                  )}
                </div>
              )}

              {editModal.group.study_status === 'created' && (
                <div className="flex flex-col gap-1">
                  <label className="text-sm font-medium text-slate-700">Максимальна кількість студентів</label>
                  <input
                    type="number"
                    min={editModal.group.current_students_count ?? 1}
                    className={fieldCls(!!editErrors.max_students)}
                    value={editForm.max_students}
                    onChange={(e) => { setEditForm((f) => ({ ...f, max_students: e.target.value })); setEditErrors((er) => ({ ...er, max_students: '' })); }}
                  />
                  <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.max_students}</p>
                </div>
              )}

              {editModal.group.study_status === 'studying' && (
                <div className="flex flex-col gap-1">
                  <label className="text-sm font-medium text-slate-700">Статус навчання</label>
                  <select
                    className={inputCls}
                    value={editForm.study_status}
                    onChange={(e) => handleStatusChange(e.target.value)}
                  >
                    <option value="studying">{STATUS_LABELS['studying']}</option>
                    <option value="finished">{STATUS_LABELS['finished']}</option>
                  </select>
                </div>
              )}
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setEditModal({ open: false, group: null, categoryId: null })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleSaveEdit}
                disabled={editLoading || editInstructorsLoading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {editLoading ? 'Збереження…' : 'Зберегти'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ════════════════════════════════════════
          Confirm Status Change Modal
      ════════════════════════════════════════ */}
      {pendingStatus && (
        <div className="fixed inset-0 z-[70] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-xs p-6">
            <h3 className="text-base font-bold text-slate-800 mb-2">Підтвердити зміну статусу</h3>
            <p className="text-sm text-slate-600 mb-5">
              Ви впевнені, що хочете змінити статус з{' '}
              <span className="font-semibold">{STATUS_LABELS[editForm.study_status]}</span> на{' '}
              <span className="font-semibold">{STATUS_LABELS[pendingStatus]}</span>? Цю дію не можна скасувати.
            </p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setPendingStatus(null)}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleConfirmStatusChange}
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
      {genModal.open && genModal.group && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Генерувати розклад</h2>
              <button
                onClick={() => setGenModal({ open: false, group: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
              <p className="text-sm text-slate-500">
                {genModal.group.name} — {genModal.group.category_name}
              </p>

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
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setGenModal({ open: false, group: null })}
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
        <div className="fixed inset-0 z-[70] flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg max-h-[80vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">
                Згенерований розклад{' '}
                <span className="text-slate-400 text-base font-normal">
                  ({previewModal.slots.length} слотів)
                </span>
              </h2>
              <button
                onClick={() => setPreviewModal({ open: false, groupId: null, slots: [] })}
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
                    {slot.cabinet && (
                      <span className="ml-2 text-xs text-slate-500">{slot.cabinet.name}</span>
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
                onClick={() => setPreviewModal({ open: false, groupId: null, slots: [] })}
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
                      'cabinet_id',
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
                <label className="text-sm font-medium text-slate-700">Кабінет</label>
                {slotParamsLoading ? (
                  <div className="h-9 flex items-center gap-2">
                    <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                    <span className="text-xs text-slate-400">Завантаження варіантів…</span>
                  </div>
                ) : (
                  <select
                    className={inputCls}
                    value={editSlotForm.cabinet_id ?? ''}
                    onChange={(e) =>
                      handleSlotFieldChange(
                        'cabinet_id',
                        e.target.value ? Number(e.target.value) : null,
                        null,
                      )
                    }
                  >
                    <option value="">— Немає —</option>
                    {slotParams.cabinets.map((c) => (
                      <option key={c.id} value={c.id}>{c.name}</option>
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
