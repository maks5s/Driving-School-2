import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import CloseIcon from '@mui/icons-material/Close';
import CheckIcon from '@mui/icons-material/Check';
import CloseOutlinedIcon from '@mui/icons-material/CloseOutlined';
import { getAllStudyRequests, processStudyRequest } from '../api/students';
import { getGroupsCreatedByCategory } from '../api/groups';

const PAGE_SIZES = [25, 50, 100];

function StatusBadge({ status }) {
  if (status === 'pending')
    return <span className="inline-flex px-2 py-0.5 rounded-full bg-amber-100 text-amber-700 text-xs font-medium">Очікує</span>;
  if (status === 'accepted')
    return <span className="inline-flex px-2 py-0.5 rounded-full bg-green-100 text-green-700 text-xs font-medium">Прийнято</span>;
  if (status === 'rejected')
    return <span className="inline-flex px-2 py-0.5 rounded-full bg-red-100 text-red-700 text-xs font-medium">Відхилено</span>;
  return <span className="inline-flex px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 text-xs font-medium">{status}</span>;
}

const baseSel = 'px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white';

export default function AdminRequestsPage() {
  const [statusFilter, setStatusFilter] = useState('');
  const [pageSize, setPageSize] = useState(25);
  const [page, setPage] = useState(1);

  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [reloadTrigger, setReloadTrigger] = useState(0);

  const [acceptModal, setAcceptModal] = useState({ open: false, request: null });
  const [groups, setGroups] = useState([]);
  const [groupsLoading, setGroupsLoading] = useState(false);
  const [selectedGroup, setSelectedGroup] = useState('');
  const [groupError, setGroupError] = useState('');
  const [acceptLoading, setAcceptLoading] = useState(false);

  const [rejectModal, setRejectModal] = useState({ open: false, request: null });
  const [rejectLoading, setRejectLoading] = useState(false);

  useEffect(() => {
    let cancelled = false;
    const params = { page_size: pageSize, page_number: page };
    if (statusFilter) params.request_status = statusFilter;

    (async () => {
      setLoading(true);
      try {
        const { data } = await getAllStudyRequests(params);
        if (cancelled) return;
        setItems(data.study_requests || []);
        setTotal(data.total_study_requests || 0);
      } catch {
        if (!cancelled) toast.error('Не вдалося завантажити заявки');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [statusFilter, pageSize, page, reloadTrigger]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  const handleOpenAccept = async (request) => {
    setAcceptModal({ open: true, request });
    setSelectedGroup('');
    setGroupError('');
    setGroupsLoading(true);
    try {
      const { data } = await getGroupsCreatedByCategory(request.category_id, request.transmission_id);
      setGroups(data || []);
    } catch {
      toast.error('Не вдалося завантажити групи');
      setAcceptModal({ open: false, request: null });
    } finally {
      setGroupsLoading(false);
    }
  };

  const handleAccept = async () => {
    if (!selectedGroup) {
      setGroupError('Група обов\'язкова');
      return;
    }
    setAcceptLoading(true);
    try {
      await processStudyRequest(acceptModal.request.id, {
        request_status: 'accepted',
        group_id: Number(selectedGroup),
      });
      toast.success('Заявку прийнято');
      setAcceptModal({ open: false, request: null });
      setReloadTrigger((t) => t + 1);
    } catch {
      // interceptor handles toast
    } finally {
      setAcceptLoading(false);
    }
  };

  const handleOpenReject = (request) => {
    setRejectModal({ open: true, request });
  };

  const handleReject = async () => {
    setRejectLoading(true);
    try {
      await processStudyRequest(rejectModal.request.id, {
        request_status: 'rejected',
        group_id: null,
      });
      toast.success('Заявку відхилено');
      setRejectModal({ open: false, request: null });
      setReloadTrigger((t) => t + 1);
    } catch {
      // interceptor handles toast
    } finally {
      setRejectLoading(false);
    }
  };

  return (
    <div className="h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 overflow-hidden flex flex-col w-full px-6 py-8 min-h-0 max-w-6xl mx-auto">
        <div className="mb-6 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Заявки на навчання</h1>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-4 shrink-0 mr-auto">
          <div className="flex flex-wrap gap-3 items-end">
            <div className="flex flex-col gap-1 min-w-[160px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Статус</label>
              <select
                className={baseSel}
                value={statusFilter}
                onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
              >
                <option value="">Всі</option>
                <option value="pending">Очікує</option>
                <option value="accepted">Прийнято</option>
                <option value="rejected">Відхилено</option>
              </select>
            </div>
            <div className="flex flex-col gap-1 min-w-[100px]">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wide">Розмір сторінки</label>
              <select
                className={baseSel}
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
            <div className="flex items-center justify-center h-40 text-slate-400 text-sm">Заявки не знайдено</div>
          ) : (
            <div className="overflow-auto flex-1">
              <table className="w-full text-sm min-w-[700px]">
                <thead className="sticky top-0 z-10">
                  <tr className="bg-slate-50 border-b border-slate-200">
                    <th className="px-4 py-3 text-left font-semibold text-slate-600 whitespace-nowrap">Email</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-600 whitespace-nowrap">Студент</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-600 whitespace-nowrap">Категорія + Трансмісія</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Статус</th>
                    <th className="px-4 py-3 text-center font-semibold text-slate-600 whitespace-nowrap">Дії</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((item, i) => (
                    <tr
                      key={item.id}
                      className={'border-b border-slate-100 last:border-0 ' + (i % 2 === 0 ? 'bg-white' : 'bg-slate-50/50')}
                    >
                      <td className="px-4 py-3 text-slate-700">{item.email}</td>
                      <td className="px-4 py-3 text-slate-800 font-medium whitespace-nowrap">{item.student_initials}</td>
                      <td className="px-4 py-3 text-slate-700 whitespace-nowrap">{item.category_transmission_name}</td>
                      <td className="px-4 py-3 text-center">
                        <StatusBadge status={item.request_status} />
                      </td>
                      <td className="px-4 py-3 text-center">
                        {item.request_status === 'pending' && (
                          <div className="flex items-center justify-center gap-2">
                            <button
                              onClick={() => handleOpenAccept(item)}
                              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-green-50 text-green-700 text-xs font-medium hover:bg-green-100 transition"
                            >
                              <CheckIcon sx={{ fontSize: 14 }} /> Прийняти
                            </button>
                            <button
                              onClick={() => handleOpenReject(item)}
                              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-red-50 text-red-700 text-xs font-medium hover:bg-red-100 transition"
                            >
                              <CloseOutlinedIcon sx={{ fontSize: 14 }} /> Відхилити
                            </button>
                          </div>
                        )}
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

      {/* Accept Modal */}
      {acceptModal.open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm flex flex-col">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
              <div>
                <h2 className="text-lg font-bold text-slate-800">Прийняти заявку</h2>
                {acceptModal.request && (
                  <p className="text-xs text-slate-500 mt-0.5">
                    {acceptModal.request.student_initials} — {acceptModal.request.category_transmission_name}
                  </p>
                )}
              </div>
              <button
                onClick={() => setAcceptModal({ open: false, request: null })}
                className="text-slate-400 hover:text-slate-600 transition"
              >
                <CloseIcon />
              </button>
            </div>
            <div className="px-6 py-5 space-y-4">
              {groupsLoading ? (
                <div className="flex items-center justify-center h-24 text-slate-400 text-sm">Завантаження груп…</div>
              ) : (
                <div className="flex flex-col gap-1">
                  <label className="text-sm font-medium text-slate-700">Навчальна група</label>
                  <select
                    className={
                      'px-3 py-2 border rounded-lg text-sm outline-none transition w-full bg-white ' +
                      (groupError
                        ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
                        : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
                    }
                    value={selectedGroup}
                    onChange={(e) => { setSelectedGroup(e.target.value); setGroupError(''); }}
                  >
                    <option value="">Оберіть групу…</option>
                    {groups.map((g) => (
                      <option key={g.id} value={g.id}>{g.name}</option>
                    ))}
                  </select>
                  {groups.length === 0 && (
                    <p className="text-xs text-amber-600 mt-1">Немає доступних груп для цієї категорії та трансмісії</p>
                  )}
                  <p className="text-xs text-red-500 min-h-[1rem]">{groupError}</p>
                </div>
              )}
            </div>
            <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-3">
              <button
                onClick={() => setAcceptModal({ open: false, request: null })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleAccept}
                disabled={acceptLoading || groupsLoading}
                className="px-4 py-2 bg-green-600 text-white rounded-lg text-sm font-semibold hover:bg-green-700 transition disabled:opacity-50"
              >
                {acceptLoading ? 'Збереження…' : 'Прийняти'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Reject Confirmation Modal */}
      {rejectModal.open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-xs p-6">
            <h3 className="text-base font-bold text-slate-800 mb-2">Відхилити заявку</h3>
            <p className="text-sm text-slate-600 mb-5">
              Ви впевнені, що хочете відхилити заявку від{' '}
              <span className="font-semibold">{rejectModal.request?.student_initials}</span> на{' '}
              <span className="font-semibold">{rejectModal.request?.category_transmission_name}</span>?
            </p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setRejectModal({ open: false, request: null })}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Скасувати
              </button>
              <button
                onClick={handleReject}
                disabled={rejectLoading}
                className="px-4 py-2 bg-red-600 text-white rounded-lg text-sm font-semibold hover:bg-red-700 transition disabled:opacity-50"
              >
                {rejectLoading ? 'Відхилення…' : 'Відхилити'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
