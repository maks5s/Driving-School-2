import { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Radio,
  RadioGroup,
  FormControlLabel,
  CircularProgress,
} from '@mui/material';
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf';
import { getStudentDetails } from '../../api/students';
import { exportSchedule } from '../../api/schedule';
import { toast } from 'react-toastify';

export default function ExportModal({ entityType, entityId, onClose }) {
  const isStudent = entityType === 'student';
  const isGroup = entityType === 'group';

  const [mode, setMode] = useState('date_range');

  const today = new Date();
  const firstOfMonth = new Date(today.getFullYear(), today.getMonth(), 1);
  const lastOfMonth = new Date(today.getFullYear(), today.getMonth() + 1, 0);
  const fmt = (d) =>
    `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

  const [startDate, setStartDate] = useState(fmt(firstOfMonth));
  const [endDate, setEndDate] = useState(fmt(lastOfMonth));
  const [studyPlans, setStudyPlans] = useState([]);
  const [selectedPlanId, setSelectedPlanId] = useState('');
  const [loadingPlans, setLoadingPlans] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (!isStudent || mode !== 'study_plan') return;
    setLoadingPlans(true);
    getStudentDetails(entityId)
      .then(({ data }) => {
        const plans = data.study_plans || [];
        setStudyPlans(plans);
        if (plans.length > 0) setSelectedPlanId(String(plans[0].id));
      })
      .catch(() => toast.error('Не вдалося завантажити навчальні плани'))
      .finally(() => setLoadingPlans(false));
  }, [isStudent, mode, entityId]);

  const validate = () => {
    if (mode === 'date_range') {
      if (!startDate || !endDate) {
        toast.warning('Вкажіть дату початку та кінця діапазону');
        return false;
      }
      if (startDate > endDate) {
        toast.warning('Дата початку повинна бути раніше дати кінця');
        return false;
      }
    }
    if (mode === 'study_plan' && !selectedPlanId) {
      toast.warning('Оберіть навчальний план');
      return false;
    }
    return true;
  };

  const handleSubmit = async () => {
    if (!validate()) return;

    const payload = {
      entity_type: entityType,
      entity_id: entityId,
      start_date: mode === 'date_range' ? startDate : null,
      end_date: mode === 'date_range' ? endDate : null,
      study_plan_id: mode === 'study_plan' ? Number(selectedPlanId) : null,
      export_all: mode === 'all' ? true : false,
    };

    setSubmitting(true);
    try {
      const { data: blob } = await exportSchedule(payload);
      const url = URL.createObjectURL(new Blob([blob], { type: 'application/pdf' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `schedule_${entityType}_${entityId}.pdf`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      toast.success('Розклад успішно завантажено');
      onClose();
    } catch (err) {
      let message = 'Не вдалося завантажити розклад';
      const responseData = err.response?.data;
      if (responseData instanceof Blob) {
        try {
          const text = await responseData.text();
          const json = JSON.parse(text);
          const detail = json.detail;
          if (typeof detail === 'string') message = detail;
          else if (detail) message = JSON.stringify(detail);
        } catch {
          // use default message
        }
      }
      toast.error(message);
    } finally {
      setSubmitting(false);
    }
  };

  const canSubmit =
    !submitting &&
    !(isStudent && mode === 'study_plan' && (loadingPlans || studyPlans.length === 0));

  return (
    <Dialog open onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle sx={{ fontWeight: 600, color: '#1e293b', pb: 1 }}>
        Експорт розкладу у PDF
      </DialogTitle>

      <DialogContent sx={{ pt: 1 }}>
        <div className="space-y-4">
          {/* Mode selection */}
          {(isStudent || isGroup) && (
            <div>
              <p className="text-xs font-medium text-slate-500 uppercase tracking-wide mb-2">
                Режим
              </p>
              <RadioGroup
                value={mode}
                onChange={(e) => setMode(e.target.value)}
                row
              >
                <FormControlLabel
                  value="date_range"
                  control={<Radio size="small" />}
                  label={<span className="text-sm text-slate-700">Діапазон дат</span>}
                />
                {isStudent && (
                  <FormControlLabel
                    value="study_plan"
                    control={<Radio size="small" />}
                    label={<span className="text-sm text-slate-700">Навчальний план</span>}
                  />
                )}
                {isGroup && (
                  <FormControlLabel
                    value="all"
                    control={<Radio size="small" />}
                    label={<span className="text-sm text-slate-700">Весь розклад</span>}
                  />
                )}
              </RadioGroup>
            </div>
          )}

          {/* Date range inputs */}
          {mode === 'date_range' && (
            <div className="flex gap-3">
              <div className="flex-1">
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Дата початку
                </label>
                <input
                  type="date"
                  value={startDate}
                  max={endDate || undefined}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              <div className="flex-1">
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Дата кінця
                </label>
                <input
                  type="date"
                  value={endDate}
                  min={startDate || undefined}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>
          )}

          {/* Study plan selector */}
          {isStudent && mode === 'study_plan' && (
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                Навчальний план
              </label>
              {loadingPlans ? (
                <div className="flex items-center gap-2 py-2 text-sm text-slate-500">
                  <CircularProgress size={14} />
                  Завантаження…
                </div>
              ) : studyPlans.length === 0 ? (
                <p className="text-sm text-slate-400 italic">Навчальні плани відсутні</p>
              ) : (
                <select
                  value={selectedPlanId}
                  onChange={(e) => setSelectedPlanId(e.target.value)}
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {studyPlans.map((plan) => (
                    <option key={plan.id} value={plan.id}>
                      {[plan.category_transmission_name, plan.group_name]
                        .filter(Boolean)
                        .join(' — ')}
                    </option>
                  ))}
                </select>
              )}
            </div>
          )}

          {/* "All" mode hint */}
          {isGroup && mode === 'all' && (
            <p className="text-sm text-slate-500 bg-slate-50 rounded-lg px-3 py-2">
              Буде завантажено всі теоретичні заняття групи за весь час.
            </p>
          )}
        </div>
      </DialogContent>

      <DialogActions sx={{ px: 3, pb: 2.5, gap: 1 }}>
        <button
          onClick={onClose}
          disabled={submitting}
          className="px-4 py-2 rounded-lg text-sm font-medium text-slate-600 hover:bg-slate-100 transition-colors disabled:opacity-50"
        >
          Відмінити
        </button>
        <button
          onClick={handleSubmit}
          disabled={!canSubmit}
          className="flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium bg-blue-600 text-white hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {submitting ? (
            <CircularProgress size={14} sx={{ color: 'white' }} />
          ) : (
            <PictureAsPdfIcon sx={{ fontSize: 16 }} />
          )}
          Завантажити PDF
        </button>
      </DialogActions>
    </Dialog>
  );
}
