import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import AddIcon from '@mui/icons-material/Add';
import CloseIcon from '@mui/icons-material/Close';
import { useAuth } from '../contexts/AuthContext';
import { getStudentMe } from '../api/users';
import { getStudentRequests, createStudentRequest } from '../api/students';
import { getAllCategories, getAllTransmissions } from '../api/categories';
import { getCategoriesActive, getTransmissionsActive, getCategoryTransmissionsActive } from '../api/groups';

function StatusBadge({ status }) {
  if (status === 'pending')
    return <span className="inline-flex px-2 py-0.5 rounded-full bg-amber-100 text-amber-700 text-xs font-medium">Очікує</span>;
  if (status === 'accepted')
    return <span className="inline-flex px-2 py-0.5 rounded-full bg-green-100 text-green-700 text-xs font-medium">Прийнято</span>;
  if (status === 'rejected')
    return <span className="inline-flex px-2 py-0.5 rounded-full bg-red-100 text-red-700 text-xs font-medium">Відхилено</span>;
  return <span className="inline-flex px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 text-xs font-medium">{status}</span>;
}

const selectCls = (hasError, disabled) =>
  'px-3 py-2 border rounded-lg text-sm outline-none transition w-full ' +
  (disabled
    ? 'bg-slate-100 text-slate-400 cursor-not-allowed border-slate-200'
    : hasError
    ? 'bg-white border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
    : 'bg-white border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10');

const EMPTY_FORM = { category_id: '', transmission_id: '' };
const EMPTY_ERRORS = { category_id: '', transmission_id: '' };

export default function StudentRequestsPage() {
  const { entityId } = useAuth();

  const [loading, setLoading] = useState(true);
  const [requests, setRequests] = useState([]);
  const [studyPlans, setStudyPlans] = useState([]);
  const [allCategories, setAllCategories] = useState([]);
  const [allTransmissions, setAllTransmissions] = useState([]);
  const [reloadTrigger, setReloadTrigger] = useState(0);

  const [createModal, setCreateModal] = useState(false);
  const [activeCategories, setActiveCategories] = useState([]);
  const [activeTransmissions, setActiveTransmissions] = useState([]);
  const [activeCTs, setActiveCTs] = useState([]);
  const [loadingModalData, setLoadingModalData] = useState(false);
  const [createForm, setCreateForm] = useState(EMPTY_FORM);
  const [createErrors, setCreateErrors] = useState(EMPTY_ERRORS);
  const [createLoading, setCreateLoading] = useState(false);

  useEffect(() => {
    if (!entityId) return;
    let cancelled = false;
    (async () => {
      setLoading(true);
      try {
        const [meRes, reqRes, catRes, transRes] = await Promise.all([
          getStudentMe(),
          getStudentRequests(entityId),
          getAllCategories(),
          getAllTransmissions(),
        ]);
        if (cancelled) return;
        setStudyPlans(meRes.data?.study_plans || []);
        setRequests(reqRes.data || []);
        setAllCategories(catRes.data || []);
        setAllTransmissions(transRes.data || []);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити заявки');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [entityId, reloadTrigger]);

  const hasPendingRequest = requests.some((r) => r.request_status === 'pending');
  const hasActiveStudyPlan = studyPlans.some((p) => p.passed_practice === false);
  const createButtonDisabled = loading || hasPendingRequest || hasActiveStudyPlan;

  const getCategoryName = (id) => allCategories.find((c) => c.id === id)?.name ?? String(id);
  const getTransmissionName = (id) => allTransmissions.find((t) => t.id === id)?.name ?? String(id);

  const handleOpenCreate = async () => {
    setCreateForm(EMPTY_FORM);
    setCreateErrors(EMPTY_ERRORS);
    setCreateModal(true);
    setLoadingModalData(true);
    try {
      const [catRes, transRes, ctRes] = await Promise.all([
        getCategoriesActive(),
        getTransmissionsActive(),
        getCategoryTransmissionsActive(),
      ]);
      setActiveCategories(catRes.data || []);
      setActiveTransmissions(transRes.data || []);
      setActiveCTs(ctRes.data || []);
    } catch {
      toast.error('Не вдалося завантажити дані форми');
      setCreateModal(false);
    } finally {
      setLoadingModalData(false);
    }
  };

  const availableTransmissions = createForm.category_id
    ? activeTransmissions.filter((t) => {
        const hasCT = activeCTs.some(
          (ct) => ct.category_id === Number(createForm.category_id) && ct.transmission_id === t.id
        );
        const alreadyAccepted = requests.some(
          (r) =>
            r.category_id === Number(createForm.category_id) &&
            r.transmission_id === t.id &&
            r.request_status === 'accepted'
        );
        return hasCT && !alreadyAccepted;
      })
    : [];

  const patchCreate = (field, value) => {
    setCreateForm((f) => {
      const next = { ...f, [field]: value };
      if (field === 'category_id') next.transmission_id = '';
      return next;
    });
    setCreateErrors((e) => ({ ...e, [field]: '' }));
  };

  const handleCreate = async () => {
    const errs = {
      category_id: !createForm.category_id ? 'Категорія обов\'язкова' : '',
      transmission_id: !createForm.transmission_id ? 'Трансмісія обов\'язкова' : '',
    };
    setCreateErrors(errs);
    if (Object.values(errs).some(Boolean)) return;
    setCreateLoading(true);
    try {
      await createStudentRequest({
        student_id: entityId,
        category_id: Number(createForm.category_id),
        transmission_id: Number(createForm.transmission_id),
      });
      toast.success('Заявку успішно подано');
      setCreateModal(false);
      setReloadTrigger((t) => t + 1);
    } catch {
      // interceptor handles toast
    } finally {
      setCreateLoading(false);
    }
  };

  return (
    <div className="h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 overflow-hidden flex flex-col w-full px-6 py-8 min-h-0 max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Мої заявки</h1>
          <div className="flex flex-col items-end gap-1">
            <button
              onClick={handleOpenCreate}
              disabled={createButtonDisabled}
              className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <AddIcon sx={{ fontSize: 18 }} />
              Нова заявка
            </button>
            {hasPendingRequest && (
              <p className="text-xs text-amber-600">У вас вже є заявка в очікуванні</p>
            )}
            {!hasPendingRequest && hasActiveStudyPlan && (
              <p className="text-xs text-amber-600">У вас є активний навчальний план</p>
            )}
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden flex-1 flex flex-col min-h-0">
          {loading ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Завантаження…</div>
          ) : requests.length === 0 ? (
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Заявок ще немає</div>
          ) : (
            <div className="overflow-auto flex-1">
              <table className="w-full text-sm">
                <thead className="sticky top-0 z-10">
                  <tr className="bg-slate-50 border-b border-slate-200">
                    <th className="px-4 py-3 text-left font-semibold text-slate-600 whitespace-nowrap">Категорія</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-600 whitespace-nowrap">Трансмісія</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Статус</th>
                  </tr>
                </thead>
                <tbody>
                  {requests.map((r, i) => (
                    <tr
                      key={r.id}
                      className={'border-b border-slate-100 last:border-0 ' + (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')}
                    >
                      <td className="px-4 py-3 text-slate-800 font-medium">{getCategoryName(r.category_id)}</td>
                      <td className="px-4 py-3 text-slate-700">{getTransmissionName(r.transmission_id)}</td>
                      <td className="px-4 py-3 text-center">
                        <StatusBadge status={r.request_status} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>

      {createModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
              <h2 className="text-lg font-bold text-slate-800">Нова заявка</h2>
              <button onClick={() => setCreateModal(false)} className="text-slate-400 hover:text-slate-600 transition">
                <CloseIcon />
              </button>
            </div>
            <div className="px-6 py-5 space-y-4">
              {loadingModalData ? (
                <div className="flex items-center justify-center h-24 text-slate-400 text-sm">Завантаження…</div>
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
                      {activeCategories.map((c) => (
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
                    {createForm.category_id && availableTransmissions.length === 0 ? (
                      <p className="text-xs text-amber-600 min-h-[1rem]">Немає доступних трансмісій для цієї категорії</p>
                    ) : (
                      <p className="text-xs text-red-500 min-h-[1rem]">{createErrors.transmission_id}</p>
                    )}
                  </div>
                </>
              )}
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
                disabled={createLoading || loadingModalData}
                className="px-4 py-2 bg-blue-700 text-white rounded-lg text-sm font-semibold hover:bg-blue-800 transition disabled:opacity-50"
              >
                {createLoading ? 'Надсилання…' : 'Подати'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
