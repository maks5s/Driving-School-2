import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import EditIcon from '@mui/icons-material/Edit';
import AddIcon from '@mui/icons-material/Add';
import CloseIcon from '@mui/icons-material/Close';
import { getTransmissions, createTransmission, updateTransmission } from '../api/categories';

const PAGE_SIZES = [25, 50, 100];

function fieldCls(hasError) {
  return (
    'px-3 py-2 border rounded-lg text-sm outline-none transition w-full bg-white ' +
    (hasError
      ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

function validateName(name) {
  const n = name.trim();
  if (!n) return "Назва обов'язкова";
  if (n.length > 50) return 'Назва не може перевищувати 50 символів';
  return '';
}

export default function AdminTransmissionsPage() {
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [sortOrder, setSortOrder] = useState('asc');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  const [transmissions, setTransmissions] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);

  const [createModal, setCreateModal] = useState(false);
  const [createName, setCreateName] = useState('');
  const [createError, setCreateError] = useState('');
  const [createLoading, setCreateLoading] = useState(false);

  const [editModal, setEditModal] = useState({ open: false, transmission: null });
  const [editName, setEditName] = useState('');
  const [editError, setEditError] = useState('');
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
        const { data } = await getTransmissions(params);
        if (cancelled) return;
        setTransmissions(data.transmissions || []);
        setTotal(data.total_transmissions || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити трансмісії');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [search, sortOrder, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  const handleOpenCreate = () => {
    setCreateName('');
    setCreateError('');
    setCreateModal(true);
  };

  const handleCreate = async () => {
    const err = validateName(createName);
    setCreateError(err);
    if (err) return;
    setCreateLoading(true);
    try {
      await createTransmission({ name: createName.trim() });
      toast.success('Трансмісію створено');
      setCreateModal(false);
      setReloadTrigger((t) => t + 1);
    } catch {
      // interceptor handles toast
    } finally {
      setCreateLoading(false);
    }
  };

  const handleOpenEdit = (trans) => {
    setEditName(trans.name);
    setEditError('');
    setEditModal({ open: true, transmission: trans });
  };

  const handleSaveEdit = async () => {
    const err = validateName(editName);
    setEditError(err);
    if (err) return;
    setEditLoading(true);
    try {
      await updateTransmission(editModal.transmission.id, { name: editName.trim() });
      toast.success('Трансмісію оновлено');
      setEditModal({ open: false, transmission: null });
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
      <main className="flex-1 overflow-hidden flex flex-col max-w-3xl mx-auto w-full px-6 py-8 min-h-0">
        <div className="flex items-center justify-between mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Трансмісії</h1>
          <button
            onClick={handleOpenCreate}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition"
          >
            <AddIcon sx={{ fontSize: 18 }} />
            Нова трансмісія
          </button>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-4 shrink-0">
          <div className="flex flex-wrap gap-3 items-end">
            <div className="flex flex-col gap-1 min-w-[200px] flex-1">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Пошук</label>
              <input
                type="text"
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10"
                placeholder="Назва трансмісії…"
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
          ) : transmissions.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Трансмісії не знайдено</div>
          ) : (
            <div className="overflow-y-auto flex-1">
              <table className="w-full text-sm">
                <thead className="sticky top-0 z-10">
                  <tr className="bg-slate-50 border-b border-slate-200">
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Назва</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Дії</th>
                  </tr>
                </thead>
                <tbody>
                  {transmissions.map((trans, i) => (
                    <tr
                      key={trans.id}
                      className={'border-b border-slate-100 last:border-0 ' + (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')}
                    >
                      <td className="px-4 py-3 text-slate-800 font-medium">{trans.name}</td>
                      <td className="px-4 py-3 text-center">
                        <button
                          onClick={() => handleOpenEdit(trans)}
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

      {/* ── Create Modal ── */}
      {createModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
              <h2 className="text-lg font-bold text-slate-800">Нова трансмісія</h2>
              <button onClick={() => setCreateModal(false)} className="text-slate-400 hover:text-slate-600 transition">
                <CloseIcon />
              </button>
            </div>
            <div className="px-6 py-5">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Назва</label>
                <input
                  type="text"
                  className={fieldCls(!!createError)}
                  placeholder="напр. Механічна"
                  value={createName}
                  onChange={(e) => { setCreateName(e.target.value); setCreateError(''); }}
                  onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
                  autoFocus
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createError}</p>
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

      {/* ── Edit Modal ── */}
      {editModal.open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
              <h2 className="text-lg font-bold text-slate-800">Редагувати трансмісію</h2>
              <button onClick={() => setEditModal({ open: false, transmission: null })} className="text-slate-400 hover:text-slate-600 transition">
                <CloseIcon />
              </button>
            </div>
            <div className="px-6 py-5">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Назва</label>
                <input
                  type="text"
                  className={fieldCls(!!editError)}
                  value={editName}
                  onChange={(e) => { setEditName(e.target.value); setEditError(''); }}
                  onKeyDown={(e) => e.key === 'Enter' && handleSaveEdit()}
                  autoFocus
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editError}</p>
              </div>
            </div>
            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3">
              <button
                onClick={() => setEditModal({ open: false, transmission: null })}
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
