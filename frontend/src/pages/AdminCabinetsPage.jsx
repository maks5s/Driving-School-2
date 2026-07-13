import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import EditIcon from '@mui/icons-material/Edit';
import AddIcon from '@mui/icons-material/Add';
import CloseIcon from '@mui/icons-material/Close';
import CheckIcon from '@mui/icons-material/Check';
import { getCabinets, createCabinet, updateCabinet } from '../api/cabinets';

function fieldCls(hasError) {
  return (
    'px-3 py-2 border rounded-lg text-sm outline-none transition w-full bg-white ' +
    (hasError
      ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

const PAGE_SIZES = [25, 50, 100];

const inputCls =
  'px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white w-full';

export default function AdminCabinetsPage() {
  // ── Filters ──
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [sortOrder, setSortOrder] = useState('asc');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  // ── Table data ──
  const [cabinets, setCabinets] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);

  // ── Create modal ──
  const [createModal, setCreateModal] = useState(false);
  const [createName, setCreateName] = useState('');
  const [createLoading, setCreateLoading] = useState(false);

  // ── Edit modal ──
  const [editModal, setEditModal] = useState({ open: false, cabinet: null });
  const [editName, setEditName] = useState('');
  const [editCapacity, setEditCapacity] = useState('');
  const [editActive, setEditActive] = useState(true);
  const [editLoading, setEditLoading] = useState(false);
  const [createCapacity, setCreateCapacity] = useState('');
  const [createErrors, setCreateErrors] = useState({ name: '', capacity: '' });
  const [editErrors, setEditErrors] = useState({ name: '', capacity: '' });

  // ── Deactivate confirm modal ──
  const [confirmDeactivate, setConfirmDeactivate] = useState(false);

  // Debounce search input
  useEffect(() => {
    const t = setTimeout(() => {
      setSearch(searchInput);
      setPage(1);
    }, 400);
    return () => clearTimeout(t);
  }, [searchInput]);

  // Load cabinets
  useEffect(() => {
    let cancelled = false;
    const params = {
      sort_order: sortOrder,
      page_size: pageSize,
      page_number: page,
    };
    if (search.trim()) params.search = search.trim();
    if (statusFilter === 'active') params.is_active = true;
    if (statusFilter === 'inactive') params.is_active = false;

    (async () => {
      setLoading(true);
      try {
        const { data } = await getCabinets(params);
        if (cancelled) return;
        setCabinets(data.cabinets || []);
        setTotal(data.total_cabinets || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити кабінети');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [search, statusFilter, sortOrder, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  // ── Create ──
  const handleOpenCreate = () => {
    setCreateName('');
    setCreateCapacity('');
    setCreateErrors({ name: '', capacity: '' });
    setCreateModal(true);
  };

  const handleCreate = async () => {
    const name = createName.trim();
    const capVal = parseInt(createCapacity, 10);
    const errs = {
      name: !name
        ? 'Назва кабінету обов\'язкова'
        : name.length > 50
        ? 'Назва кабінету не повинна перевищувати 50 символів'
        : '',
      capacity: !createCapacity || isNaN(capVal)
        ? 'Вмістимість обов\'язкова'
        : capVal < 1
        ? 'Мінімальне значення — 1'
        : '',
    };
    setCreateErrors(errs);
    if (Object.values(errs).some(Boolean)) return;
    setCreateLoading(true);
    try {
      await createCabinet({ name, capacity: capVal });
      toast.success('Кабінет створено');
      setCreateModal(false);
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor shows toast
    } finally {
      setCreateLoading(false);
    }
  };

  // ── Edit ──
  const handleOpenEdit = (cabinet) => {
    setEditName(cabinet.name);
    setEditCapacity(String(cabinet.capacity ?? ''));
    setEditActive(cabinet.is_active);
    setEditErrors({ name: '', capacity: '' });
    setConfirmDeactivate(false);
    setEditModal({ open: true, cabinet });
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

  const handleSaveEdit = async () => {
    const name = editName.trim();
    const capVal = parseInt(editCapacity, 10);
    const errs = {
      name: !name
        ? 'Назва кабінету обов\'язкова'
        : name.length > 50
        ? 'Назва кабінету не повинна перевищувати 50 символів'
        : '',
      capacity: !editCapacity || isNaN(capVal)
        ? 'Вмістимість обов\'язкова'
        : capVal < 1
        ? 'Мінімальне значення — 1'
        : '',
    };
    setEditErrors(errs);
    if (Object.values(errs).some(Boolean)) return;
    setEditLoading(true);
    try {
      await updateCabinet(editModal.cabinet.id, { name, is_active: editActive, capacity: capVal });
      toast.success('Кабінет оновлено');
      setEditModal({ open: false, cabinet: null });
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor shows toast
    } finally {
      setEditLoading(false);
    }
  };

  return (
    <div className="h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 overflow-hidden flex flex-col max-w-4xl mx-auto w-full px-6 py-8 min-h-0">
        <div className="flex items-center justify-between mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Кабінети</h1>
          <button
            onClick={handleOpenCreate}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition"
          >
            <AddIcon sx={{ fontSize: 18 }} />
            Новий кабінет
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
                placeholder="Назва кабінету…"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
              />
            </div>

            <div className="flex flex-col gap-1 min-w-[140px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Статус</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={statusFilter}
                onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
              >
                <option value="all">Всі</option>
                <option value="active">Активний</option>
                <option value="inactive">Неактивний</option>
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
                {PAGE_SIZES.map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* ── Table ── */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden mb-4 flex-1 flex flex-col min-h-0">
          {loading ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Завантаження…</div>
          ) : cabinets.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">
              Кабінети не знайдено
            </div>
          ) : (
            <div className="overflow-y-auto flex-1">
              <table className="w-full text-sm">
                <thead className="sticky top-0 z-10">
                  <tr className="bg-slate-50 border-b border-slate-200">
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Назва</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Вмістимість</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Статус</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Дії</th>
                  </tr>
                </thead>
                <tbody>
                  {cabinets.map((cabinet, i) => (
                    <tr
                      key={cabinet.id}
                      className={
                        'border-b border-slate-100 last:border-0 ' +
                        (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')
                      }
                    >
                      <td className="px-4 py-3 text-slate-800 font-medium">{cabinet.name}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{cabinet.capacity ?? '—'}</td>
                      <td className="px-4 py-3 text-center">
                        {cabinet.is_active ? (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-100 text-green-700 text-xs font-medium">
                            <CheckIcon sx={{ fontSize: 12 }} /> Активний
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-slate-100 text-slate-500 text-xs font-medium">
                            <CloseIcon sx={{ fontSize: 12 }} /> Неактивний
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <button
                          onClick={() => handleOpenEdit(cabinet)}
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

      {/* Create Cabinet Modal */}
      {createModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Новий кабінет</h2>
              <button
                onClick={() => setCreateModal(false)}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="px-6 py-5 space-y-4">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Назва кабінету</label>
                <input
                  type="text"
                  className={fieldCls(!!createErrors.name)}
                  placeholder="напр. Кабінет 101"
                  value={createName}
                  onChange={(e) => { setCreateName(e.target.value); setCreateErrors((er) => ({ ...er, name: '' })); }}
                  onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
                  autoFocus
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.name}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Вмістимість</label>
                <input
                  type="number"
                  min="1"
                  className={fieldCls(!!createErrors.capacity)}
                  placeholder="Кількість місць"
                  value={createCapacity}
                  onChange={(e) => { setCreateCapacity(e.target.value); setCreateErrors((er) => ({ ...er, capacity: '' })); }}
                  onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.capacity}</p>
              </div>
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
                disabled={createLoading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {createLoading ? 'Створення…' : 'Створити'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Edit Cabinet Modal */}
      {editModal.open && editModal.cabinet && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Редагувати кабінет</h2>
              <button
                onClick={() => setEditModal({ open: false, cabinet: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="px-6 py-5 space-y-5">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Назва кабінету</label>
                <input
                  type="text"
                  className={fieldCls(!!editErrors.name)}
                  value={editName}
                  onChange={(e) => { setEditName(e.target.value); setEditErrors((er) => ({ ...er, name: '' })); }}
                  autoFocus
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.name}</p>
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Вмістимість</label>
                <input
                  type="number"
                  min="1"
                  className={fieldCls(!!editErrors.capacity)}
                  value={editCapacity}
                  onChange={(e) => { setEditCapacity(e.target.value); setEditErrors((er) => ({ ...er, capacity: '' })); }}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.capacity}</p>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-2">Активний</label>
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
                <span className="ml-3 text-sm text-slate-600">
                  {editActive ? 'Активний' : 'Неактивний'}
                </span>
              </div>
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setEditModal({ open: false, cabinet: null })}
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

      {/* Deactivate Confirmation Modal */}
      {confirmDeactivate && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-xs p-6">
            <h3 className="text-base font-bold text-slate-800 mb-2">Деактивувати кабінет</h3>
            <p className="text-sm text-slate-600 mb-5">
              Ви впевнені, що хочете деактивувати{' '}
              <span className="font-semibold">{editModal.cabinet?.name}</span>? Він більше не буде
              доступний для розкладу.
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
