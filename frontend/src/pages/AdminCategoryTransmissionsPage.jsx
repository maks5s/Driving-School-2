import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import EditIcon from '@mui/icons-material/Edit';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import AddIcon from '@mui/icons-material/Add';
import CloseIcon from '@mui/icons-material/Close';
import CheckIcon from '@mui/icons-material/Check';
import {
  getCategoryTransmissions,
  getCategoryTransmissionDetails,
  getAllCategoryTransmissions,
  createCategoryTransmission,
  updateCategoryTransmission,
  getAllCategories,
  getAllTransmissions,
} from '../api/categories';
import DurationPicker from '../components/DurationPicker';

const PAGE_SIZES = [25, 50, 100];

function parseDuration(str) {
  if (!str) return '02:00';
  return str.substring(0, 5);
}

function fieldCls(hasError) {
  return (
    'px-3 py-2 border rounded-lg text-sm outline-none transition w-full bg-white ' +
    (hasError
      ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

function selectCls(hasError, disabled) {
  return (
    'px-3 py-2 border rounded-lg text-sm outline-none transition w-full ' +
    (disabled
      ? 'bg-slate-100 text-slate-400 cursor-not-allowed border-slate-200'
      : hasError
      ? 'bg-white border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'bg-white border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

function validateInt(val, label) {
  if (val === '' || val === null || val === undefined) return `${label} обов'язкове`;
  const n = Number(val);
  if (!Number.isInteger(n) || n < 1 || n > 100) return 'Має бути цілим числом від 1 до 100';
  return '';
}

const EMPTY_CREATE = {
  category_id: '',
  transmission_id: '',
  practice_lessons_amount: '20',
  practice_lesson_duration: '02:00',
  description: '',
};

const EMPTY_CREATE_ERRORS = {
  category_id: '',
  transmission_id: '',
  practice_lessons_amount: '',
  description: '',
};

const EMPTY_EDIT = {
  practice_lessons_amount: '',
  practice_lesson_duration: '02:00',
  description: '',
};

const EMPTY_EDIT_ERRORS = { practice_lessons_amount: '', description: '' };

export default function AdminCategoryTransmissionsPage() {
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [activeFilter, setActiveFilter] = useState('all');
  const [sortOrder, setSortOrder] = useState('asc');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);

  // Info modal
  const [infoModal, setInfoModal] = useState({ open: false, data: null, loading: false });

  // Create modal
  const [createModal, setCreateModal] = useState(false);
  const [createForm, setCreateForm] = useState(EMPTY_CREATE);
  const [createErrors, setCreateErrors] = useState(EMPTY_CREATE_ERRORS);
  const [createLoading, setCreateLoading] = useState(false);
  const [allCategories, setAllCategories] = useState([]);
  const [allTransmissions, setAllTransmissions] = useState([]);
  const [existingCTs, setExistingCTs] = useState([]);
  const [loadingModalData, setLoadingModalData] = useState(false);

  // Edit modal
  const [editModal, setEditModal] = useState({ open: false, catId: null, transId: null });
  const [editForm, setEditForm] = useState(EMPTY_EDIT);
  const [editErrors, setEditErrors] = useState(EMPTY_EDIT_ERRORS);
  const [editLoading, setEditLoading] = useState(false);
  const [editActive, setEditActive] = useState(true);
  const [confirmDeactivate, setConfirmDeactivate] = useState(false);

  useEffect(() => {
    const t = setTimeout(() => { setSearch(searchInput); setPage(1); }, 400);
    return () => clearTimeout(t);
  }, [searchInput]);

  useEffect(() => {
    let cancelled = false;
    const params = { sort_order: sortOrder, page_size: pageSize, page_number: page };
    if (search.trim()) params.search = search.trim();
    if (activeFilter === 'active') params.is_active = true;
    if (activeFilter === 'inactive') params.is_active = false;

    (async () => {
      setLoading(true);
      try {
        const { data } = await getCategoryTransmissions(params);
        if (cancelled) return;
        setItems(data.category_transmissions || []);
        setTotal(data.total_category_transmissions || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити комбінації категорій і трансмісій');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [search, activeFilter, sortOrder, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  // ── Info modal ──
  const handleOpenInfo = async (item) => {
    setInfoModal({ open: true, data: null, loading: true });
    try {
      const { data } = await getCategoryTransmissionDetails(item.category_id, item.transmission_id);
      setInfoModal({ open: true, data, loading: false });
    } catch {
      toast.error('Не вдалося завантажити деталі');
      setInfoModal({ open: false, data: null, loading: false });
    }
  };

  // ── Create modal ──
  const handleOpenCreate = async () => {
    setCreateForm(EMPTY_CREATE);
    setCreateErrors(EMPTY_CREATE_ERRORS);
    setCreateModal(true);
    setLoadingModalData(true);
    try {
      const [catRes, transRes, ctRes] = await Promise.all([
        getAllCategories(),
        getAllTransmissions(),
        getAllCategoryTransmissions(),
      ]);
      setAllCategories(catRes.data || []);
      setAllTransmissions(transRes.data || []);
      setExistingCTs(ctRes.data || []);
    } catch {
      toast.error('Не вдалося завантажити дані форми');
      setCreateModal(false);
    } finally {
      setLoadingModalData(false);
    }
  };

  const availableTransmissions = createForm.category_id
    ? allTransmissions.filter(
        (t) => !existingCTs.some(
          (ct) => ct.category_id === Number(createForm.category_id) && ct.transmission_id === t.id
        )
      )
    : [];

  const patchCreate = (field, value) => {
    setCreateForm((f) => {
      const updated = { ...f, [field]: value };
      if (field === 'category_id') updated.transmission_id = '';
      return updated;
    });
    setCreateErrors((e) => ({ ...e, [field]: '' }));
  };

  const handleCreate = async () => {
    const desc = createForm.description.trim();
    const errs = {
      category_id: !createForm.category_id ? "Категорія обов'язкова" : '',
      transmission_id: !createForm.transmission_id ? "Трансмісія обов'язкова" : '',
      practice_lessons_amount: validateInt(createForm.practice_lessons_amount, 'Кількість практичних занять'),
      description: !desc
        ? "Опис обов'язковий"
        : desc.length > 255
        ? 'Опис не може перевищувати 255 символів'
        : '',
    };
    setCreateErrors(errs);
    if (Object.values(errs).some(Boolean)) return;
    setCreateLoading(true);
    try {
      await createCategoryTransmission({
        category_id: Number(createForm.category_id),
        transmission_id: Number(createForm.transmission_id),
        practice_lessons_amount: Number(createForm.practice_lessons_amount),
        practice_lesson_duration: createForm.practice_lesson_duration + ':00',
        description: desc,
      });
      toast.success('Комбінацію створено');
      setCreateModal(false);
      setReloadTrigger((t) => t + 1);
    } catch {
      // interceptor handles toast
    } finally {
      setCreateLoading(false);
    }
  };

  // ── Edit modal ──
  const handleOpenEdit = async (item) => {
    setEditModal({ open: true, catId: item.category_id, transId: item.transmission_id, name: item.category_transmission_name });
    setEditForm({ ...EMPTY_EDIT, loading: true });
    setEditErrors(EMPTY_EDIT_ERRORS);
    setConfirmDeactivate(false);
    try {
      const { data } = await getCategoryTransmissionDetails(item.category_id, item.transmission_id);
      setEditActive(data.is_active);
      setEditForm({
        practice_lessons_amount: String(data.practice_lessons_amount),
        practice_lesson_duration: parseDuration(data.practice_lesson_duration),
        description: data.description || '',
      });
    } catch {
      toast.error('Не вдалося завантажити деталі');
      setEditModal({ open: false, catId: null, transId: null });
    }
  };

  const handleToggleActive = (value) => {
    if (!value && editActive) {
      setConfirmDeactivate(true);
    } else {
      setEditActive(value);
    }
  };

  const handleConfirmDeactivate = () => {
    setEditActive(false);
    setConfirmDeactivate(false);
  };

  const patchEdit = (field, value) => {
    setEditForm((f) => ({ ...f, [field]: value }));
    setEditErrors((e) => ({ ...e, [field]: '' }));
  };

  const handleSaveEdit = async () => {
    const desc = (editForm.description || '').trim();
    const errs = {
      practice_lessons_amount: validateInt(editForm.practice_lessons_amount, 'Кількість практичних занять'),
      description: !desc
        ? "Опис обов'язковий"
        : desc.length > 255
        ? 'Опис не може перевищувати 255 символів'
        : '',
    };
    setEditErrors(errs);
    if (Object.values(errs).some(Boolean)) return;
    setEditLoading(true);
    try {
      await updateCategoryTransmission(editModal.catId, editModal.transId, {
        practice_lessons_amount: Number(editForm.practice_lessons_amount),
        practice_lesson_duration: editForm.practice_lesson_duration + ':00',
        description: desc,
        is_active: editActive,
      });
      toast.success('Комбінацію оновлено');
      setEditModal({ open: false, catId: null, transId: null });
      setReloadTrigger((t) => t + 1);
    } catch {
      // interceptor handles toast
    } finally {
      setEditLoading(false);
    }
  };

  return (
    <div className="h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 overflow-hidden flex flex-col w-full px-6 py-8 min-h-0 max-w-6xl mx-auto">
        <div className="flex items-center justify-between mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Категорія + Трансмісія</h1>
          <button
            onClick={handleOpenCreate}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition"
          >
            <AddIcon sx={{ fontSize: 18 }} />
            Нова комбінація
          </button>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-4 shrink-0">
          <div className="flex flex-wrap gap-3 items-end">
            <div className="flex flex-col gap-1 min-w-[180px] flex-1">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Пошук</label>
              <input
                type="text"
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10"
                placeholder="Назва…"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
              />
            </div>
            <div className="flex flex-col gap-1 min-w-[140px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Статус</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={activeFilter}
                onChange={(e) => { setActiveFilter(e.target.value); setPage(1); }}
              >
                <option value="all">Всі</option>
                <option value="active">Активні</option>
                <option value="inactive">Неактивні</option>
              </select>
            </div>
            <div className="flex flex-col gap-1 min-w-[120px]">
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
                {PAGE_SIZES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden mb-4 flex-1 flex flex-col min-h-0">
          {loading ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Завантаження…</div>
          ) : items.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Комбінації не знайдено</div>
          ) : (
            <div className="overflow-auto flex-1">
              <table className="w-full text-sm min-w-[900px]">
                <thead className="sticky top-0 z-10">
                  <tr className="bg-slate-50 border-b border-slate-200">
                    <th className="px-4 py-3 text-left font-semibold text-slate-600 whitespace-nowrap">Назва</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Теор. занять</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Тривалість теорії</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Мін. вік</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Практ. занять</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Тривалість практики</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Статус</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Дії</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((item, i) => (
                    <tr
                      key={`${item.category_id}-${item.transmission_id}`}
                      className={'border-b border-slate-100 last:border-0 ' + (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')}
                    >
                      <td className="px-4 py-3 text-slate-800 font-medium whitespace-nowrap">{item.category_transmission_name}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{item.theory_lessons_amount}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{item.theory_lesson_duration?.substring(0, 5)}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{item.age_to_get}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{item.practice_lessons_amount}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{item.practice_lesson_duration?.substring(0, 5)}</td>
                      <td className="px-4 py-3 text-center">
                        {item.is_active ? (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-100 text-green-700 text-xs font-medium">
                            <CheckIcon sx={{ fontSize: 12 }} /> Активна
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-slate-100 text-slate-500 text-xs font-medium">
                            Неактивна
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <div className="flex items-center justify-center gap-2">
                          <button
                            onClick={() => handleOpenInfo(item)}
                            className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-slate-100 text-slate-600 text-xs font-medium hover:bg-slate-200 transition"
                          >
                            <InfoOutlinedIcon sx={{ fontSize: 14 }} /> Інфо
                          </button>
                          <button
                            onClick={() => handleOpenEdit(item)}
                            className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-blue-50 text-blue-700 text-xs font-medium hover:bg-blue-100 transition"
                          >
                            <EditIcon sx={{ fontSize: 14 }} /> Редагувати
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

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

      {/* ── Info Modal ── */}
      {infoModal.open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-md flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
              <h2 className="text-lg font-bold text-slate-800">Деталі комбінації</h2>
              <button onClick={() => setInfoModal({ open: false, data: null, loading: false })} className="text-slate-400 hover:text-slate-600 transition">
                <CloseIcon />
              </button>
            </div>
            {infoModal.loading ? (
              <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Завантаження…</div>
            ) : infoModal.data && (
              <div className="px-6 py-5 space-y-3">
                <InfoRow label="Назва" value={infoModal.data.category_transmission_name} />
                <InfoRow label="Теор. занять" value={infoModal.data.theory_lessons_amount} />
                <InfoRow label="Тривалість теорії" value={infoModal.data.theory_lesson_duration?.substring(0, 5)} />
                <InfoRow label="Мін. вік" value={infoModal.data.age_to_get} />
                <InfoRow label="Практ. занять" value={infoModal.data.practice_lessons_amount} />
                <InfoRow label="Тривалість практики" value={infoModal.data.practice_lesson_duration?.substring(0, 5)} />
                <InfoRow
                  label="Статус"
                  value={
                    infoModal.data.is_active ? (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-100 text-green-700 text-xs font-medium">
                        <CheckIcon sx={{ fontSize: 12 }} /> Активна
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-slate-100 text-slate-500 text-xs font-medium">
                        Неактивна
                      </span>
                    )
                  }
                />
                <div className="flex flex-col gap-1">
                  <span className="text-xs font-medium text-slate-500 uppercase tracking-wide">Опис</span>
                  <p className="text-sm text-slate-700 bg-slate-50 rounded-lg px-3 py-2 min-h-[2.5rem]">
                    {infoModal.data.description || <span className="text-slate-400 italic">Опис відсутній</span>}
                  </p>
                </div>
              </div>
            )}
            <div className="px-6 py-4 border-t border-slate-200 flex justify-end">
              <button
                onClick={() => setInfoModal({ open: false, data: null, loading: false })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Закрити
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── Create Modal ── */}
      {createModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-md flex flex-col max-h-[90vh]">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Нова комбінація</h2>
              <button onClick={() => setCreateModal(false)} className="text-slate-400 hover:text-slate-600 transition">
                <CloseIcon />
              </button>
            </div>
            <div className="px-6 py-5 space-y-4 overflow-y-auto flex-1">
              {loadingModalData ? (
                <div className="flex items-center justify-center h-32 text-slate-400 text-sm">Завантаження…</div>
              ) : (
                <>
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">Категорія</label>
                    <select
                      className={selectCls(!!createErrors.category_id, false)}
                      value={createForm.category_id}
                      onChange={(e) => patchCreate('category_id', e.target.value)}
                    >
                      <option value="">Оберіть категорію…</option>
                      {allCategories.map((c) => (
                        <option key={c.id} value={c.id}>{c.name}</option>
                      ))}
                    </select>
                    <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.category_id}</p>
                  </div>
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">Трансмісія</label>
                    <select
                      className={selectCls(!!createErrors.transmission_id, !createForm.category_id)}
                      value={createForm.transmission_id}
                      onChange={(e) => patchCreate('transmission_id', e.target.value)}
                      disabled={!createForm.category_id}
                    >
                      <option value="">
                        {createForm.category_id ? 'Оберіть трансмісію…' : 'Спочатку оберіть категорію'}
                      </option>
                      {availableTransmissions.map((t) => (
                        <option key={t.id} value={t.id}>{t.name}</option>
                      ))}
                    </select>
                    {createForm.category_id && availableTransmissions.length === 0 && (
                      <p className="text-xs text-amber-600 min-h-[1rem]">Всі трансмісії вже прив'язані до цієї категорії</p>
                    )}
                    {(!createForm.category_id || availableTransmissions.length > 0) && (
                      <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.transmission_id}</p>
                    )}
                  </div>
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">Кількість практичних занять</label>
                    <input
                      type="number"
                      className={fieldCls(!!createErrors.practice_lessons_amount)}
                      min={1}
                      max={100}
                      step={1}
                      value={createForm.practice_lessons_amount}
                      onChange={(e) => patchCreate('practice_lessons_amount', e.target.value)}
                    />
                    <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.practice_lessons_amount}</p>
                  </div>
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">Тривалість практичного заняття</label>
                    <DurationPicker
                      value={createForm.practice_lesson_duration}
                      onChange={(v) => patchCreate('practice_lesson_duration', v)}
                    />
                  </div>
                  <div className="flex flex-col gap-1">
                    <label className="text-sm font-medium text-slate-700">Опис</label>
                    <textarea
                      className={
                        'px-3 py-2 border rounded-lg text-sm outline-none transition bg-white w-full resize-none ' +
                        (createErrors.description
                          ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
                          : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
                      }
                      rows={3}
                      placeholder="Опис курсу…"
                      value={createForm.description}
                      onChange={(e) => { patchCreate('description', e.target.value); }}
                      maxLength={255}
                    />
                    <div className="flex justify-between items-center min-h-[1rem]">
                      <p className="text-xs text-red-500">{createErrors.description}</p>
                      <p className="text-xs text-slate-400">{createForm.description.length}/255</p>
                    </div>
                  </div>
                </>
              )}
            </div>
            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setCreateModal(false)}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleCreate}
                disabled={createLoading || loadingModalData}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {createLoading ? 'Створення…' : 'Створити'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── Edit Modal ── */}
      {editModal.open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
              <div>
                <h2 className="text-lg font-bold text-slate-800">Редагувати комбінацію</h2>
                {editModal.name && <p className="text-xs text-slate-500 mt-0.5">{editModal.name}</p>}
              </div>
              <button onClick={() => setEditModal({ open: false, catId: null, transId: null })} className="text-slate-400 hover:text-slate-600 transition">
                <CloseIcon />
              </button>
            </div>
            {editForm.loading ? (
              <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Завантаження…</div>
            ) : (
              <div className="px-6 py-5 space-y-4">
                <div className="flex flex-col gap-1">
                  <label className="text-sm font-medium text-slate-700">Кількість практичних занять</label>
                  <input
                    type="number"
                    className={fieldCls(!!editErrors.practice_lessons_amount)}
                    min={1}
                    max={100}
                    step={1}
                    value={editForm.practice_lessons_amount}
                    onChange={(e) => patchEdit('practice_lessons_amount', e.target.value)}
                    autoFocus
                  />
                  <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.practice_lessons_amount}</p>
                </div>
                <div className="flex flex-col gap-1">
                  <label className="text-sm font-medium text-slate-700">Тривалість практичного заняття</label>
                  <DurationPicker
                    value={editForm.practice_lesson_duration}
                    onChange={(v) => patchEdit('practice_lesson_duration', v)}
                  />
                </div>
                <div className="flex flex-col gap-1">
                  <label className="text-sm font-medium text-slate-700">Опис</label>
                  <textarea
                    className={
                      'px-3 py-2 border rounded-lg text-sm outline-none transition bg-white w-full resize-none ' +
                      (editErrors.description
                        ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
                        : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
                    }
                    rows={3}
                    value={editForm.description}
                    onChange={(e) => patchEdit('description', e.target.value)}
                    maxLength={255}
                  />
                  <div className="flex justify-between items-center min-h-[1rem]">
                    <p className="text-xs text-red-500">{editErrors.description}</p>
                    <p className="text-xs text-slate-400">{(editForm.description || '').length}/255</p>
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-2">Активна</label>
                  <div className="flex items-center gap-3">
                    <button
                      type="button"
                      onClick={() => handleToggleActive(!editActive)}
                      className={
                        'relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none ' +
                        (editActive ? 'bg-blue-600' : 'bg-slate-300')
                      }
                      role="switch"
                      aria-checked={editActive}
                    >
                      <span
                        className={
                          'inline-block h-4 w-4 transform rounded-full bg-white shadow transition-transform ' +
                          (editActive ? 'translate-x-6' : 'translate-x-1')
                        }
                      />
                    </button>
                    <span className="text-sm text-slate-600">{editActive ? 'Активна' : 'Неактивна'}</span>
                  </div>
                </div>
              </div>
            )}
            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3">
              <button
                onClick={() => setEditModal({ open: false, catId: null, transId: null })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleSaveEdit}
                disabled={editLoading || editForm.loading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {editLoading ? 'Збереження…' : 'Зберегти'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── Deactivate Confirmation Modal ── */}
      {confirmDeactivate && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-xs p-6">
            <h3 className="text-base font-bold text-slate-800 mb-2">Деактивувати комбінацію</h3>
            <p className="text-sm text-slate-600 mb-5">
              Ви впевнені, що хочете деактивувати{' '}
              <span className="font-semibold">{editModal.name}</span>? Вона більше не буде доступна для заявок на навчання.
            </p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setConfirmDeactivate(false)}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleConfirmDeactivate}
                className="px-4 py-2 bg-red-600 text-white rounded-lg text-sm font-semibold hover:bg-red-700 transition"
              >
                Деактивувати
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function InfoRow({ label, value }) {
  return (
    <div className="flex items-center justify-between py-1.5 border-b border-slate-100 last:border-0">
      <span className="text-xs font-medium text-slate-500 uppercase tracking-wide">{label}</span>
      <span className="text-sm text-slate-800 font-medium">{value}</span>
    </div>
  );
}
