import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import EditIcon from '@mui/icons-material/Edit';
import AddIcon from '@mui/icons-material/Add';
import CloseIcon from '@mui/icons-material/Close';
import CheckIcon from '@mui/icons-material/Check';
import {
  getVehicles,
  createVehicle,
  updateVehicle,
  getAllCategories,
  getAllTransmissions,
  getAllCategoryTransmissions,
} from '../api/vehicles';

const PAGE_SIZES = [25, 50, 100];

function fieldCls(hasError) {
  return (
    'px-3 py-2 border rounded-lg text-sm outline-none transition w-full bg-white ' +
    (hasError
      ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

const EMPTY_CREATE_ERRORS = { brand: '', model: '', plate: '', year: '', category: '', transmission: '' };
const EMPTY_EDIT_ERRORS = { brand: '', model: '', plate: '', year: '' };

export default function AdminVehiclesPage() {
  // ── Reference data ──
  const [categories, setCategories] = useState([]);
  const [transmissions, setTransmissions] = useState([]);
  const [categoryTransmissions, setCategoryTransmissions] = useState([]);

  // ── Filters ──
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [ctFilter, setCtFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [sortBy, setSortBy] = useState('brand');
  const [sortOrder, setSortOrder] = useState('asc');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  // ── Table data ──
  const [vehicles, setVehicles] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);

  // ── Create modal ──
  const [createModal, setCreateModal] = useState(false);
  const [createBrand, setCreateBrand] = useState('');
  const [createModel, setCreateModel] = useState('');
  const [createPlate, setCreatePlate] = useState('');
  const [createYear, setCreateYear] = useState('');
  const [createCatId, setCreateCatId] = useState('');
  const [createTransId, setCreateTransId] = useState('');
  const [createErrors, setCreateErrors] = useState(EMPTY_CREATE_ERRORS);
  const [createLoading, setCreateLoading] = useState(false);

  // ── Edit modal ──
  const [editModal, setEditModal] = useState({ open: false, vehicle: null });
  const [editBrand, setEditBrand] = useState('');
  const [editModel, setEditModel] = useState('');
  const [editPlate, setEditPlate] = useState('');
  const [editYear, setEditYear] = useState('');
  const [editActive, setEditActive] = useState(true);
  const [editErrors, setEditErrors] = useState(EMPTY_EDIT_ERRORS);
  const [editLoading, setEditLoading] = useState(false);

  // ── Deactivate confirm modal ──
  const [confirmDeactivate, setConfirmDeactivate] = useState(false);

  // Load reference data once
  useEffect(() => {
    Promise.all([
      getAllCategories(),
      getAllTransmissions(),
      getAllCategoryTransmissions(),
    ])
      .then(([catRes, transRes, ctRes]) => {
        setCategories(catRes.data || []);
        setTransmissions(transRes.data || []);
        setCategoryTransmissions(ctRes.data || []);
      })
      .catch(() => toast.error('Не вдалося завантажити довідкові дані'));
  }, []);

  // Debounce search
  useEffect(() => {
    const t = setTimeout(() => {
      setSearch(searchInput);
      setPage(1);
    }, 400);
    return () => clearTimeout(t);
  }, [searchInput]);

  // Load vehicles
  useEffect(() => {
    let cancelled = false;
    const params = {
      sort_by: sortBy,
      sort_order: sortOrder,
      page_size: pageSize,
      page_number: page,
    };
    if (search.trim()) params.search = search.trim();
    if (statusFilter === 'active') params.is_active = true;
    if (statusFilter === 'inactive') params.is_active = false;
    if (ctFilter) {
      const [catId, transId] = ctFilter.split('-');
      params.category_id = Number(catId);
      params.transmission_id = Number(transId);
    }

    (async () => {
      setLoading(true);
      try {
        const { data } = await getVehicles(params);
        if (cancelled) return;
        setVehicles(data.vehicles || []);
        setTotal(data.total_vehicles || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити транспортні засоби');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [search, ctFilter, statusFilter, sortBy, sortOrder, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  const ctOptions = categoryTransmissions.map((ct) => {
    const cat = categories.find((c) => c.id === ct.category_id);
    const trans = transmissions.find((t) => t.id === ct.transmission_id);
    return {
      value: `${ct.category_id}-${ct.transmission_id}`,
      label: cat && trans ? `${cat.name} ${trans.name}` : `${ct.category_id}-${ct.transmission_id}`,
    };
  });

  const availableCategories = categories.filter((cat) =>
    categoryTransmissions.some((ct) => ct.category_id === cat.id)
  );

  const availableTransmissions = createCatId
    ? transmissions.filter((trans) =>
        categoryTransmissions.some(
          (ct) => ct.category_id === Number(createCatId) && ct.transmission_id === trans.id
        )
      )
    : [];

  // ── Create ──
  const handleOpenCreate = () => {
    setCreateBrand('');
    setCreateModel('');
    setCreatePlate('');
    setCreateYear('');
    setCreateCatId('');
    setCreateTransId('');
    setCreateErrors(EMPTY_CREATE_ERRORS);
    setCreateModal(true);
  };

  const handleCreate = async () => {
    const brand = createBrand.trim();
    const model = createModel.trim();
    const plate = createPlate.trim();
    const year = Number(createYear);
    const errs = {
      brand: !brand
        ? "Марка обов'язкова"
        : brand.length > 50
        ? 'Марка не може перевищувати 50 символів'
        : '',
      model: !model
        ? "Модель обов'язкова"
        : model.length > 50
        ? 'Модель не може перевищувати 50 символів'
        : '',
      plate: !plate
        ? "Номерний знак обов'язковий"
        : plate.length > 20
        ? 'Номерний знак не може перевищувати 20 символів'
        : '',
      year: !createYear
        ? "Рік виробництва обов'язковий"
        : year < 1970 || year > 3000
        ? 'Рік має бути більше 1970'
        : '',
      category: createCatId ? '' : "Категорія обов'язкова",
      transmission: createTransId ? '' : "Трансмісія обов'язкова",
    };
    setCreateErrors(errs);
    if (Object.values(errs).some(Boolean)) return;

    setCreateLoading(true);
    try {
      await createVehicle({
        brand,
        model,
        license_plate: plate,
        manufacture_year: year,
        category_id: Number(createCatId),
        transmission_id: Number(createTransId),
      });
      toast.success('Транспортний засіб створено');
      setCreateModal(false);
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor handles toast
    } finally {
      setCreateLoading(false);
    }
  };

  // ── Edit ──
  const handleOpenEdit = (vehicle) => {
    setEditBrand(vehicle.brand);
    setEditModel(vehicle.model);
    setEditPlate(vehicle.license_plate);
    setEditYear(String(vehicle.manufacture_year));
    setEditActive(vehicle.is_active);
    setEditErrors(EMPTY_EDIT_ERRORS);
    setConfirmDeactivate(false);
    setEditModal({ open: true, vehicle });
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
    const brand = editBrand.trim();
    const model = editModel.trim();
    const plate = editPlate.trim();
    const year = Number(editYear);
    const errs = {
      brand: !brand
        ? "Марка обов'язкова"
        : brand.length > 50
        ? 'Марка не може перевищувати 50 символів'
        : '',
      model: !model
        ? "Модель обов'язкова"
        : model.length > 50
        ? 'Модель не може перевищувати 50 символів'
        : '',
      plate: !plate
        ? "Номерний знак обов'язковий"
        : plate.length > 20
        ? 'Номерний знак не може перевищувати 20 символів'
        : '',
      year: !editYear
        ? "Рік виробництва обов'язковий"
        : year < 1970 || year > 3000
        ? 'Рік має бути більше 1970'
        : '',
    };
    setEditErrors(errs);
    if (Object.values(errs).some(Boolean)) return;

    setEditLoading(true);
    try {
      await updateVehicle(editModal.vehicle.id, {
        brand,
        model,
        license_plate: plate,
        manufacture_year: year,
        is_active: editActive,
      });
      toast.success('Транспортний засіб оновлено');
      setEditModal({ open: false, vehicle: null });
      setReloadTrigger((t) => t + 1);
    } catch {
      // axios interceptor handles toast
    } finally {
      setEditLoading(false);
    }
  };

  return (
    <div className="h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 overflow-hidden flex flex-col max-w-6xl mx-auto w-full px-6 py-8 min-h-0">
        <div className="flex items-center justify-between mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Транспортні засоби</h1>
          <button
            onClick={handleOpenCreate}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition"
          >
            <AddIcon sx={{ fontSize: 18 }} />
            Новий транспортний засіб
          </button>
        </div>

        {/* ── Filters ── */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-4 shrink-0">
          <div className="flex flex-wrap gap-3 items-end">
            <div className="flex flex-col gap-1 min-w-[180px] flex-1">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Пошук</label>
              <input
                type="text"
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10"
                placeholder="Марка, модель, номер…"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
              />
            </div>

            <div className="flex flex-col gap-1 min-w-[170px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Категорія + Трансмісія</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={ctFilter}
                onChange={(e) => { setCtFilter(e.target.value); setPage(1); }}
              >
                <option value="">Всі</option>
                {ctOptions.map((opt) => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-1 min-w-[130px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Статус</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={statusFilter}
                onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
              >
                <option value="all">Всі</option>
                <option value="active">Активні</option>
                <option value="inactive">Неактивні</option>
              </select>
            </div>

            <div className="flex flex-col gap-1 min-w-[140px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Сортувати за</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={sortBy}
                onChange={(e) => { setSortBy(e.target.value); setPage(1); }}
              >
                <option value="brand">Маркою</option>
                <option value="model">Моделлю</option>
                <option value="license_plate">Номерним знаком</option>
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
          ) : vehicles.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Транспортні засоби не знайдено</div>
          ) : (
            <div className="overflow-y-auto flex-1">
              <table className="w-full text-sm">
                <thead className="sticky top-0 z-10">
                  <tr className="bg-slate-50 border-b border-slate-200">
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Марка</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Модель</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Номерний знак</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Рік</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-600">Категорія / Трансмісія</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Статус</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600">Дії</th>
                  </tr>
                </thead>
                <tbody>
                  {vehicles.map((vehicle, i) => (
                    <tr
                      key={vehicle.id}
                      className={
                        'border-b border-slate-100 last:border-0 ' +
                        (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')
                      }
                    >
                      <td className="px-4 py-3 text-slate-800 font-medium">{vehicle.brand}</td>
                      <td className="px-4 py-3 text-slate-700">{vehicle.model}</td>
                      <td className="px-4 py-3 text-slate-700 font-mono">{vehicle.license_plate}</td>
                      <td className="px-4 py-3 text-center text-slate-700">{vehicle.manufacture_year}</td>
                      <td className="px-4 py-3 text-slate-700">{vehicle.category_transmission_name}</td>
                      <td className="px-4 py-3 text-center">
                        {vehicle.is_active ? (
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
                          onClick={() => handleOpenEdit(vehicle)}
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

      {/* ════════════════════════════════════════
          Create Vehicle Modal
      ════════════════════════════════════════ */}
      {createModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-md flex flex-col max-h-[90vh]">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Новий транспортний засіб</h2>
              <button
                onClick={() => setCreateModal(false)}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="px-6 py-5 space-y-3 overflow-y-auto">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Марка</label>
                <input
                  type="text"
                  className={fieldCls(!!createErrors.brand)}
                  placeholder="напр. Toyota"
                  value={createBrand}
                  onChange={(e) => { setCreateBrand(e.target.value); setCreateErrors((er) => ({ ...er, brand: '' })); }}
                  autoFocus
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.brand}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Модель</label>
                <input
                  type="text"
                  className={fieldCls(!!createErrors.model)}
                  placeholder="напр. Corolla"
                  value={createModel}
                  maxLength={50}
                  onChange={(e) => { setCreateModel(e.target.value); setCreateErrors((er) => ({ ...er, model: '' })); }}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.model}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Номерний знак</label>
                <input
                  type="text"
                  className={fieldCls(!!createErrors.plate)}
                  placeholder="напр. AA1234BB"
                  value={createPlate}
                  maxLength={20}
                  onChange={(e) => { setCreatePlate(e.target.value); setCreateErrors((er) => ({ ...er, plate: '' })); }}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.plate}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Рік виробництва</label>
                <input
                  type="number"
                  className={fieldCls(!!createErrors.year)}
                  placeholder="напр. 2021"
                  min={1970}
                  max={3000}
                  value={createYear}
                  onChange={(e) => { setCreateYear(e.target.value); setCreateErrors((er) => ({ ...er, year: '' })); }}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.year}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Категорія</label>
                <select
                  className={fieldCls(!!createErrors.category)}
                  value={createCatId}
                  onChange={(e) => {
                    setCreateCatId(e.target.value);
                    setCreateTransId('');
                    setCreateErrors((er) => ({ ...er, category: '', transmission: '' }));
                  }}
                >
                  <option value="">Оберіть категорію…</option>
                  {availableCategories.map((cat) => (
                    <option key={cat.id} value={cat.id}>{cat.name}</option>
                  ))}
                </select>
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.category}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Трансмісія</label>
                <select
                  className={fieldCls(!!createErrors.transmission) + (!createCatId ? ' opacity-50 cursor-not-allowed' : '')}
                  value={createTransId}
                  onChange={(e) => { setCreateTransId(e.target.value); setCreateErrors((er) => ({ ...er, transmission: '' })); }}
                  disabled={!createCatId}
                >
                  <option value="">Оберіть трансмісію…</option>
                  {availableTransmissions.map((trans) => (
                    <option key={trans.id} value={trans.id}>{trans.name}</option>
                  ))}
                </select>
                <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.transmission}</p>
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

      {/* ════════════════════════════════════════
          Edit Vehicle Modal
      ════════════════════════════════════════ */}
      {editModal.open && editModal.vehicle && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-md flex flex-col max-h-[90vh]">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Редагувати транспортний засіб</h2>
              <button
                onClick={() => setEditModal({ open: false, vehicle: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="px-6 py-5 space-y-3 overflow-y-auto">
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Марка</label>
                <input
                  type="text"
                  className={fieldCls(!!editErrors.brand)}
                  value={editBrand}
                  onChange={(e) => { setEditBrand(e.target.value); setEditErrors((er) => ({ ...er, brand: '' })); }}
                  autoFocus
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.brand}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Модель</label>
                <input
                  type="text"
                  className={fieldCls(!!editErrors.model)}
                  value={editModel}
                  maxLength={50}
                  onChange={(e) => { setEditModel(e.target.value); setEditErrors((er) => ({ ...er, model: '' })); }}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.model}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Номерний знак</label>
                <input
                  type="text"
                  className={fieldCls(!!editErrors.plate)}
                  value={editPlate}
                  maxLength={20}
                  onChange={(e) => { setEditPlate(e.target.value); setEditErrors((er) => ({ ...er, plate: '' })); }}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.plate}</p>
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-slate-700">Рік виробництва</label>
                <input
                  type="number"
                  className={fieldCls(!!editErrors.year)}
                  min={1970}
                  max={3000}
                  value={editYear}
                  onChange={(e) => { setEditYear(e.target.value); setEditErrors((er) => ({ ...er, year: '' })); }}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.year}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-2">Активний</label>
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
                  <span className="text-sm text-slate-600">{editActive ? 'Активний' : 'Неактивний'}</span>
                </div>
              </div>
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setEditModal({ open: false, vehicle: null })}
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

      {/* ════════════════════════════════════════
          Deactivate Confirmation Modal
      ════════════════════════════════════════ */}
      {confirmDeactivate && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-xs p-6">
            <h3 className="text-base font-bold text-slate-800 mb-2">Деактивувати транспортний засіб</h3>
            <p className="text-sm text-slate-600 mb-5">
              Ви впевнені, що хочете деактивувати{' '}
              <span className="font-semibold">
                {editModal.vehicle?.brand} {editModal.vehicle?.model}
              </span>
              ? Він більше не буде доступний для практичних занять.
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
