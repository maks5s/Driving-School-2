import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import EditIcon from '@mui/icons-material/Edit';
import AddIcon from '@mui/icons-material/Add';
import CloseIcon from '@mui/icons-material/Close';
import { getCategories, createCategory, updateCategory } from '../api/categories';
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

function validateInt(val, label) {
  if (val === '' || val === null || val === undefined) return `${label} обов'язкове`;
  const n = Number(val);
  if (!Number.isInteger(n) || n < 1 || n > 100) return `Має бути цілим числом від 1 до 100`;
  return '';
}

function validateForm(f) {
  return {
    name: !f.name.trim()
      ? 'Назва обов\'язкова'
      : f.name.trim().length > 50
      ? 'Назва не повинна перевищувати 50 символів'
      : '',
    theory_lessons_amount: validateInt(f.theory_lessons_amount, 'Кількість теоретичних занять'),
    age_to_get: validateInt(f.age_to_get, 'Мінімальний вік'),
  };
}

const EMPTY_FORM = {
  name: '',
  theory_lessons_amount: '20',
  theory_lesson_duration: '02:00',
  age_to_get: '18',
};

const EMPTY_ERRORS = { name: '', theory_lessons_amount: '', age_to_get: '' };

export default function AdminCategoriesPage() {
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [sortOrder, setSortOrder] = useState('asc');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  const [categories, setCategories] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);

  const [createModal, setCreateModal] = useState(false);
  const [createForm, setCreateForm] = useState(EMPTY_FORM);
  const [createErrors, setCreateErrors] = useState(EMPTY_ERRORS);
  const [createLoading, setCreateLoading] = useState(false);

  const [editModal, setEditModal] = useState({ open: false, category: null });
  const [editForm, setEditForm] = useState(EMPTY_FORM);
  const [editErrors, setEditErrors] = useState(EMPTY_ERRORS);
  const [editLoading, setEditLoading] = useState(false);

  useEffect(() => {
    const t = setTimeout(() => { setSearch(searchInput); setPage(1); }, 400);
    return () => clearTimeout(t);
  }, [searchInput]);

  useEffect(() => {
    let cancelled = false;
    const params = { sort_order: sortOrder, page_size: pageSize, page_number: page };
    if (search.trim()) params.search = search.trim();

    (async () => {
      setLoading(true);
      try {
        const { data } = await getCategories(params);
        if (cancelled) return;
        setCategories(data.categories || []);
        setTotal(data.total_categories || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити категорії');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [search, sortOrder, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  const handleOpenCreate = () => {
    setCreateForm(EMPTY_FORM);
    setCreateErrors(EMPTY_ERRORS);
    setCreateModal(true);
  };

  const patchCreate = (field, value) => {
    setCreateForm((f) => ({ ...f, [field]: value }));
    setCreateErrors((e) => ({ ...e, [field]: '' }));
  };

  const handleCreate = async () => {
    const errs = validateForm(createForm);
    setCreateErrors(errs);
    if (Object.values(errs).some(Boolean)) return;
    setCreateLoading(true);
    try {
      await createCategory({
        name: createForm.name.trim(),
        theory_lessons_amount: Number(createForm.theory_lessons_amount),
        theory_lesson_duration: createForm.theory_lesson_duration + ':00',
        age_to_get: Number(createForm.age_to_get),
      });
      toast.success('Категорію створено');
      setCreateModal(false);
      setReloadTrigger((t) => t + 1);
    } catch {
      // interceptor handles toast
    } finally {
      setCreateLoading(false);
    }
  };

  const handleOpenEdit = (cat) => {
    setEditForm({
      name: cat.name,
      theory_lessons_amount: String(cat.theory_lessons_amount),
      theory_lesson_duration: parseDuration(cat.theory_lesson_duration),
      age_to_get: String(cat.age_to_get),
    });
    setEditErrors(EMPTY_ERRORS);
    setEditModal({ open: true, category: cat });
  };

  const patchEdit = (field, value) => {
    setEditForm((f) => ({ ...f, [field]: value }));
    setEditErrors((e) => ({ ...e, [field]: '' }));
  };

  const handleSaveEdit = async () => {
    const errs = validateForm(editForm);
    setEditErrors(errs);
    if (Object.values(errs).some(Boolean)) return;
    setEditLoading(true);
    try {
      await updateCategory(editModal.category.id, {
        name: editForm.name.trim(),
        theory_lessons_amount: Number(editForm.theory_lessons_amount),
        theory_lesson_duration: editForm.theory_lesson_duration + ':00',
        age_to_get: Number(editForm.age_to_get),
      });
      toast.success('Категорію оновлено');
      setEditModal({ open: false, category: null });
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
      <main className="flex-1 overflow-hidden flex flex-col max-w-5xl mx-auto w-full px-6 py-8 min-h-0">
        <div className="flex items-center justify-between mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Категорії</h1>
          <button
            onClick={handleOpenCreate}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition"
          >
            <AddIcon sx={{ fontSize: 18 }} />
            Нова категорія
          </button>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-4 shrink-0">
          <div className="flex flex-wrap gap-3 items-end">
            <div className="flex flex-col gap-1 min-w-[200px] flex-1">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Пошук</label>
              <input
                type="text"
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10"
                placeholder="Назва категорії…"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
              />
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
          ) : categories.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Категорії не знайдено</div>
          ) : (
            <div className="overflow-y-auto flex-1">
              <table className="w-full text-sm">
                <thead className="sticky top-0 z-10">
                  <tr className="bg-slate-50 border-b border-slate-200">
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Назва</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Теоретичні заняття</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Тривалість теорії</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Мінімальний вік</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Дії</th>
                  </tr>
                </thead>
                <tbody>
                  {categories.map((cat, i) => (
                    <tr
                      key={cat.id}
                      className={'border-b border-slate-100 last:border-0 ' + (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')}
                    >
                      <td className="px-4 py-3 text-slate-800 font-medium">{cat.name}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{cat.theory_lessons_amount}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{cat.theory_lesson_duration?.substring(0, 5)}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{cat.age_to_get}</td>
                      <td className="px-4 py-3 text-center">
                        <button
                          onClick={() => handleOpenEdit(cat)}
                          className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-blue-50 text-blue-700 text-xs font-medium hover:bg-blue-100 transition"
                        >
                          <EditIcon sx={{ fontSize: 14 }} /> Редагувати
                        </button>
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

      {/* Create Modal */}
      {createModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
              <h2 className="text-lg font-bold text-slate-800">Нова категорія</h2>
              <button onClick={() => setCreateModal(false)} className="text-slate-400 hover:text-slate-600 transition">
                <CloseIcon />
              </button>
            </div>
            <div className="px-6 py-5 space-y-4">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Назва</label>
                <input
                  type="text"
                  className={fieldCls(!!createErrors.name)}
                  placeholder="напр. B"
                  value={createForm.name}
                  onChange={(e) => patchCreate('name', e.target.value)}
                  maxLength={50}
                  autoFocus
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.name}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Кількість теоретичних занять</label>
                <input
                  type="number"
                  className={fieldCls(!!createErrors.theory_lessons_amount)}
                  min={1}
                  max={100}
                  step={1}
                  value={createForm.theory_lessons_amount}
                  onChange={(e) => patchCreate('theory_lessons_amount', e.target.value)}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.theory_lessons_amount}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Тривалість теоретичного заняття</label>
                <DurationPicker
                  value={createForm.theory_lesson_duration}
                  onChange={(v) => patchCreate('theory_lesson_duration', v)}
                />
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Мінімальний вік</label>
                <input
                  type="number"
                  className={fieldCls(!!createErrors.age_to_get)}
                  min={1}
                  max={100}
                  step={1}
                  value={createForm.age_to_get}
                  onChange={(e) => patchCreate('age_to_get', e.target.value)}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.age_to_get}</p>
              </div>
            </div>
            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3">
              <button
                onClick={() => setCreateModal(false)}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleCreate}
                disabled={createLoading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {createLoading ? 'Створення…' : 'Створити'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Edit Modal */}
      {editModal.open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
              <h2 className="text-lg font-bold text-slate-800">Редагувати категорію</h2>
              <button onClick={() => setEditModal({ open: false, category: null })} className="text-slate-400 hover:text-slate-600 transition">
                <CloseIcon />
              </button>
            </div>
            <div className="px-6 py-5 space-y-4">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Назва</label>
                <input
                  type="text"
                  className={fieldCls(!!editErrors.name)}
                  value={editForm.name}
                  onChange={(e) => patchEdit('name', e.target.value)}
                  maxLength={50}
                  autoFocus
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.name}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Кількість теоретичних занять</label>
                <input
                  type="number"
                  className={fieldCls(!!editErrors.theory_lessons_amount)}
                  min={1}
                  max={100}
                  step={1}
                  value={editForm.theory_lessons_amount}
                  onChange={(e) => patchEdit('theory_lessons_amount', e.target.value)}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.theory_lessons_amount}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Тривалість теоретичного заняття</label>
                <DurationPicker
                  value={editForm.theory_lesson_duration}
                  onChange={(v) => patchEdit('theory_lesson_duration', v)}
                />
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Мінімальний вік</label>
                <input
                  type="number"
                  className={fieldCls(!!editErrors.age_to_get)}
                  min={1}
                  max={100}
                  step={1}
                  value={editForm.age_to_get}
                  onChange={(e) => patchEdit('age_to_get', e.target.value)}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.age_to_get}</p>
              </div>
            </div>
            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3">
              <button
                onClick={() => setEditModal({ open: false, category: null })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleSaveEdit}
                disabled={editLoading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {editLoading ? 'Збереження…' : 'Зберегти'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
