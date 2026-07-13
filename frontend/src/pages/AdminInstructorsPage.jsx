import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import CheckIcon from '@mui/icons-material/Check';
import CloseIcon from '@mui/icons-material/Close';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import EditIcon from '@mui/icons-material/Edit';
import AddIcon from '@mui/icons-material/Add';
import {
  getInstructors,
  getInstructorDetails,
  registerInstructor,
  addQualification,
  deleteQualification,
  getCategoryTransmissions,
} from '../api/instructors';
import { getUserByEmail } from '../api/users';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const today = new Date();
const maxBirthDate = new Date(
  today.getFullYear() - 16,
  today.getMonth(),
  today.getDate()
).toISOString().split('T')[0];

function fieldCls(hasError) {
  return (
    'w-full px-3 py-2 border rounded-lg text-sm text-slate-800 bg-white outline-none transition ' +
    (hasError
      ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

const validate = {
  email(val) {
    if (!val) return "Email обов'язковий";
    if (val.length > 255) return 'Email не може перевищувати 255 символів';
    if (!EMAIL_RE.test(val)) return 'Невірний формат email';
    return '';
  },
  firstName(val) {
    if (!val) return "Ім'я обов'язкове";
    if (val.length > 50) return "Ім'я не може перевищувати 50 символів";
    return '';
  },
  lastName(val) {
    if (!val) return "Прізвище обов'язкове";
    if (val.length > 50) return 'Прізвище не може перевищувати 50 символів';
    return '';
  },
  patronymic(val) {
    if (val && val.length > 50) return 'По батькові не може перевищувати 50 символів';
    return '';
  },
  birthday(val) {
    if (!val) return "Дата народження обов'язкова";
    const minDate = new Date();
    minDate.setFullYear(minDate.getFullYear() - 16);
    if (new Date(val) > minDate) return 'Вік має бути не менше 16 років';
    return '';
  },
};

const SORT_OPTIONS = [
  { value: 'email', label: 'Email' },
  { value: 'last_name', label: 'Прізвищем' },
  { value: 'first_name', label: "Ім'ям" },
];

const PAGE_SIZES = [25, 50, 100];

const EMPTY_REG_FORM = { email: '', firstName: '', lastName: '', patronymic: '', birthday: '' };
const EMPTY_REG_ERRORS = { email: '', firstName: '', lastName: '', patronymic: '', birthday: '' };

export default function AdminInstructorsPage() {
  // Filters
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [catTransFilter, setCatTransFilter] = useState('');
  const [sortBy, setSortBy] = useState('email');
  const [sortOrder, setSortOrder] = useState('asc');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  // Data
  const [instructors, setInstructors] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);
  const [catTransOptions, setCatTransOptions] = useState([]);

  // Modals
  const [infoModal, setInfoModal] = useState({ open: false, instructor: null });
  const [qualModal, setQualModal] = useState({ open: false, instructor: null });
  const [regModal, setRegModal] = useState(false);

  // Register form
  const [regForm, setRegForm] = useState(EMPTY_REG_FORM);
  const [regErrors, setRegErrors] = useState(EMPTY_REG_ERRORS);
  const [regLoading, setRegLoading] = useState(false);

  // Qualifications edit
  const [qualChecked, setQualChecked] = useState({});
  const [qualLoading, setQualLoading] = useState(false);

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
    };
    if (search.trim()) params.search = search.trim();
    if (catTransFilter) {
      const [cId, tId] = catTransFilter.split('_').map(Number);
      params.category_id = cId;
      params.transmission_id = tId;
    }

    (async () => {
      setLoading(true);
      try {
        const { data } = await getInstructors(params);
        if (cancelled) return;
        setInstructors(data.instructors || []);
        setTotal(data.total_instructors || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити інструкторів');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();

    return () => { cancelled = true; };
  }, [search, catTransFilter, sortBy, sortOrder, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  const handleOpenInfo = async (instructor) => {
    try {
      const { data } = await getInstructorDetails(instructor.instructor_id);
      setInfoModal({ open: true, instructor: data });
    } catch {
      toast.error('Не вдалося завантажити деталі інструктора');
    }
  };

  const handleOpenQual = (instructor) => {
    const initial = {};
    catTransOptions.forEach((ct) => {
      const key = `${ct.category_id}_${ct.transmission_id}`;
      initial[key] = (instructor.qualifications || []).some(
        (q) => q.category_id === ct.category_id && q.transmission_id === ct.transmission_id
      );
    });
    setQualChecked(initial);
    setQualModal({ open: true, instructor });
  };

  const handleSaveQual = async () => {
    const instructor = qualModal.instructor;
    const existingKeys = new Set(
      (instructor.qualifications || []).map((q) => `${q.category_id}_${q.transmission_id}`)
    );
    const newKeys = new Set(
      Object.entries(qualChecked)
        .filter(([, v]) => v)
        .map(([k]) => k)
    );

    const toAdd = [...newKeys].filter((k) => !existingKeys.has(k));
    const toRemove = [...existingKeys].filter((k) => !newKeys.has(k));

    if (toAdd.length === 0 && toRemove.length === 0) {
      setQualModal({ open: false, instructor: null });
      return;
    }

    setQualLoading(true);
    const infoOpen = infoModal.open;
    const infoInstructorId = infoModal.instructor?.instructor_id;

    try {
      await Promise.all([
        ...toAdd.map((k) => {
          const [catId, transId] = k.split('_').map(Number);
          return addQualification(instructor.instructor_id, {
            category_id: catId,
            transmission_id: transId,
          });
        }),
        ...toRemove.map((k) => {
          const [catId, transId] = k.split('_').map(Number);
          return deleteQualification(instructor.instructor_id, catId, transId);
        }),
      ]);
      toast.success('Кваліфікації оновлено');
      setQualModal({ open: false, instructor: null });
      if (infoOpen && infoInstructorId === instructor.instructor_id) {
        const { data } = await getInstructorDetails(instructor.instructor_id);
        setInfoModal((prev) => ({ ...prev, instructor: data }));
      }
    } catch {
      // error shown by interceptor
    } finally {
      setQualLoading(false);
    }
  };

  const handleRegFormChange = (field) => (e) => {
    let val = e.target.value;
    if (field === 'email') val = val.replace(/[\s/]/g, '');
    else if (field !== 'birthday') val = val.trim();
    setRegForm((prev) => ({ ...prev, [field]: val }));
    if (validate[field]) {
      setRegErrors((prev) => ({ ...prev, [field]: validate[field](val) }));
    }
  };

  const handleRegSubmit = async (e) => {
    e.preventDefault();
    const errs = {
      email: validate.email(regForm.email),
      firstName: validate.firstName(regForm.firstName),
      lastName: validate.lastName(regForm.lastName),
      patronymic: validate.patronymic(regForm.patronymic),
      birthday: validate.birthday(regForm.birthday),
    };
    setRegErrors(errs);
    if (Object.values(errs).some(Boolean)) return;

    setRegLoading(true);
    try {
      await getUserByEmail(regForm.email);
      setRegErrors((prev) => ({ ...prev, email: 'Цей email вже зайнятий' }));
      return;
    } catch (err) {
      if (err.response?.status !== 404) return;
    } finally {
      setRegLoading(false);
    }

    setRegLoading(true);
    try {
      await registerInstructor({
        email: regForm.email,
        first_name: regForm.firstName,
        last_name: regForm.lastName,
        patronymic: regForm.patronymic || null,
        birthday: regForm.birthday,
      });
      toast.success('Інструктора зареєстровано. Надіслано лист для підтвердження email.');
      setRegModal(false);
      setRegForm(EMPTY_REG_FORM);
      setRegErrors(EMPTY_REG_ERRORS);
      setPage(1);
      setReloadTrigger((t) => t + 1);
    } catch {
      // error shown by interceptor
    } finally {
      setRegLoading(false);
    }
  };

  const handleCloseReg = () => {
    setRegModal(false);
    setRegForm(EMPTY_REG_FORM);
    setRegErrors(EMPTY_REG_ERRORS);
  };

  return (
    <div className="h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 overflow-hidden flex flex-col max-w-6xl mx-auto w-full px-6 py-8 min-h-0">
        <div className="flex items-center justify-between mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Інструктори</h1>
          <button
            onClick={() => setRegModal(true)}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition active:scale-[0.98] whitespace-nowrap"
          >
            <AddIcon sx={{ fontSize: 18 }} /> Зареєструвати інструктора
          </button>
        </div>

        {/* Filters */}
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
                onChange={(e) => {
                  setCatTransFilter(e.target.value);
                  setPage(1);
                }}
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

            <div className="flex flex-col gap-1 min-w-[140px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Сортувати за</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={sortBy}
                onChange={(e) => {
                  setSortBy(e.target.value);
                  setPage(1);
                }}
              >
                {SORT_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-1 min-w-[120px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Порядок</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={sortOrder}
                onChange={(e) => {
                  setSortOrder(e.target.value);
                  setPage(1);
                }}
              >
                <option value="asc">За зростанням</option>
                <option value="desc">За спаданням</option>
              </select>
            </div>

            <div className="flex flex-col gap-1 min-w-[100px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Розмір сторінки</label>
              <select
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white"
                value={pageSize}
                onChange={(e) => {
                  setPageSize(Number(e.target.value));
                  setPage(1);
                }}
              >
                {PAGE_SIZES.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>

          </div>
        </div>

        {/* Table */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden mb-4 flex-1 flex flex-col min-h-0">
          {loading ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Завантаження…</div>
          ) : instructors.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">
              Інструкторів не знайдено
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
                  <th className="px-4 py-3 text-center font-semibold text-slate-600">Деталі</th>
                </tr>
              </thead>
              <tbody>
                {instructors.map((ins, i) => (
                  <tr
                    key={ins.instructor_id}
                    className={
                      'border-b border-slate-100 ' +
                      (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')
                    }
                  >
                    <td className="px-4 py-3 text-slate-700">{ins.email}</td>
                    <td className="px-4 py-3 text-slate-700">
                      {[ins.last_name, ins.first_name, ins.patronymic].filter(Boolean).join(' ')}
                    </td>
                    <td className="px-4 py-3 text-slate-600">{ins.birthday}</td>
                    <td className="px-4 py-3 text-center">
                      {ins.is_email_verified ? (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-100 text-green-700 text-xs font-medium">
                          <CheckIcon sx={{ fontSize: 12 }} />
                          Підтверджено
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-red-100 text-red-600 text-xs font-medium">
                          <CloseIcon sx={{ fontSize: 12 }} />
                          Не підтверджено
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-center">
                      <button
                        onClick={() => handleOpenInfo(ins)}
                        className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-blue-50 text-blue-700 text-xs font-medium hover:bg-blue-100 transition"
                      >
                        <InfoOutlinedIcon sx={{ fontSize: 14 }} />
                        Інфо
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            </div>
          )}
        </div>

        {/* Pagination */}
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
      {infoModal.open && infoModal.instructor && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-md max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Деталі інструктора</h2>
              <button
                onClick={() => setInfoModal({ open: false, instructor: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
              <div>
                <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">Email</p>
                <p className="text-sm text-slate-800">{infoModal.instructor.email}</p>
              </div>
              <div>
                <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">ПІБ</p>
                <p className="text-sm text-slate-800">
                  {[
                    infoModal.instructor.last_name,
                    infoModal.instructor.first_name,
                    infoModal.instructor.patronymic,
                  ]
                    .filter(Boolean)
                    .join(' ')}
                </p>
              </div>
              <div>
                <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">Дата народження</p>
                <p className="text-sm text-slate-800">{infoModal.instructor.birthday}</p>
              </div>
              <div>
                <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-0.5">
                  Email підтверджено
                </p>
                {infoModal.instructor.is_email_verified ? (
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
                <p className="text-xs text-slate-400 uppercase tracking-wide font-medium mb-1.5">
                  Кваліфікації
                </p>
                {(infoModal.instructor.qualifications || []).length === 0 ? (
                  <p className="text-sm text-slate-400 italic">Кваліфікації не призначено</p>
                ) : (
                  <div className="flex flex-wrap gap-2">
                    {infoModal.instructor.qualifications.map((q) => (
                      <span
                        key={`${q.category_id}_${q.transmission_id}`}
                        className="px-2.5 py-1 rounded-full bg-blue-50 text-blue-700 text-xs font-medium border border-blue-100"
                      >
                        {q.category_transmission_name}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-between shrink-0">
              <button
                onClick={() => handleOpenQual(infoModal.instructor)}
                className="inline-flex items-center gap-1.5 px-4 py-2 bg-slate-100 text-slate-700 rounded-lg text-sm font-medium hover:bg-slate-200 transition"
              >
                <EditIcon sx={{ fontSize: 16 }} />
                Редагувати кваліфікації
              </button>
              <button
                onClick={() => setInfoModal({ open: false, instructor: null })}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-medium hover:bg-blue-800 transition"
              >
                Закрити
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── Edit Qualifications Modal ── */}
      {qualModal.open && qualModal.instructor && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/10 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm max-h-[80vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Редагувати кваліфікації</h2>
              <button
                onClick={() => setQualModal({ open: false, instructor: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-6 py-3">
              {catTransOptions.length === 0 ? (
                <p className="text-sm text-slate-400 italic py-4 text-center">
                  Комбінації категорій і трансмісій відсутні
                </p>
              ) : (
                catTransOptions.map((ct) => {
                  const key = `${ct.category_id}_${ct.transmission_id}`;
                  return (
                    <label
                      key={key}
                      className="flex items-center gap-3 cursor-pointer py-2 px-2 rounded-lg hover:bg-slate-50 transition"
                    >
                      <input
                        type="checkbox"
                        checked={!!qualChecked[key]}
                        onChange={(e) =>
                          setQualChecked((prev) => ({ ...prev, [key]: e.target.checked }))
                        }
                        className="w-4 h-4 rounded border-gray-300 accent-blue-700"
                      />
                      <span className="text-sm text-slate-700">{ct.category_transmission_name}</span>
                    </label>
                  );
                })
              )}
            </div>

            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3 shrink-0">
              <button
                onClick={() => setQualModal({ open: false, instructor: null })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleSaveQual}
                disabled={qualLoading}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {qualLoading ? 'Збереження…' : 'Зберегти'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── Register Instructor Modal ── */}
      {regModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 shrink-0">
              <h2 className="text-lg font-bold text-slate-800">Зареєструвати інструктора</h2>
              <button
                onClick={handleCloseReg}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>

            <form
              onSubmit={handleRegSubmit}
              className="flex-1 overflow-y-auto px-6 py-4 space-y-3"
              noValidate
            >
              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-gray-700">Email</label>
                <input
                  type="email"
                  className={fieldCls(!!regErrors.email)}
                  value={regForm.email}
                  onChange={handleRegFormChange('email')}
                  placeholder="instructor@example.com"
                  maxLength={255}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{regErrors.email}</p>
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-gray-700">Прізвище</label>
                <input
                  type="text"
                  className={fieldCls(!!regErrors.lastName)}
                  value={regForm.lastName}
                  onChange={handleRegFormChange('lastName')}
                  placeholder="Прізвище"
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{regErrors.lastName}</p>
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-gray-700">Ім'я</label>
                <input
                  type="text"
                  className={fieldCls(!!regErrors.firstName)}
                  value={regForm.firstName}
                  onChange={handleRegFormChange('firstName')}
                  placeholder="Ім'я"
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{regErrors.firstName}</p>
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-gray-700">
                  По батькові{' '}
                  <span className="text-xs font-normal text-gray-400">(необов'язково)</span>
                </label>
                <input
                  type="text"
                  className={fieldCls(!!regErrors.patronymic)}
                  value={regForm.patronymic}
                  onChange={handleRegFormChange('patronymic')}
                  placeholder="По батькові"
                  maxLength={50}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{regErrors.patronymic}</p>
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-sm font-medium text-gray-700">
                  Дата народження{' '}
                  <span className="text-xs font-normal text-gray-400">(мін. вік 16 років)</span>
                </label>
                <input
                  type="date"
                  className={fieldCls(!!regErrors.birthday)}
                  value={regForm.birthday}
                  onChange={handleRegFormChange('birthday')}
                  max={maxBirthDate}
                />
                <p className="text-xs text-red-500 min-h-[1rem]">{regErrors.birthday}</p>
              </div>

              <p className="text-xs text-slate-400 pt-1">
                Пароль за замовчуванням буде відповідати даті народження інструктора.
              </p>

              <div className="flex justify-end gap-3 pt-2 pb-1">
                <button
                  type="button"
                  onClick={handleCloseReg}
                  className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
                >
                  Скасувати
                </button>
                <button
                  type="submit"
                  disabled={regLoading}
                  className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {regLoading ? 'Реєстрація…' : 'Зареєструвати'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
