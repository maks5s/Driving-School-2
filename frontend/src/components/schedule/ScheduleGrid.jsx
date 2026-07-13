import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { fetchSchedule } from '../../api/schedule';
import { formatDate, getMonday } from './scheduleUtils';
import WeekView from './WeekView';
import MonthView from './MonthView';
import EventModal from './EventModal';
import ExportModal from './ExportModal';
import { toast } from 'react-toastify';
import ChevronLeftIcon from '@mui/icons-material/ChevronLeft';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import TodayIcon from '@mui/icons-material/Today';
import CalendarViewWeekIcon from '@mui/icons-material/CalendarViewWeek';
import CalendarMonthIcon from '@mui/icons-material/CalendarMonth';
import FileDownloadIcon from '@mui/icons-material/FileDownload';

const getFirstOfMonth = (date) => new Date(date.getFullYear(), date.getMonth(), 1);

const buildTitle = (viewMode, anchorDate) => {
  if (viewMode === 'week') {
    const end = new Date(anchorDate);
    end.setDate(end.getDate() + 6);
    const start = anchorDate.toLocaleDateString('uk-UA', { month: 'short', day: 'numeric' });
    const endStr = end.toLocaleDateString('uk-UA', { month: 'short', day: 'numeric', year: 'numeric' });
    return `${start} – ${endStr}`;
  }
  return anchorDate.toLocaleDateString('uk-UA', { month: 'long', year: 'numeric' });
};

export default function ScheduleGrid({ entityType, entityId }) {
  const { user } = useAuth();
  const [viewMode, setViewMode] = useState('week');
  const [anchorDate, setAnchorDate] = useState(() => getMonday(new Date()));
  const [lessons, setLessons] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedLesson, setSelectedLesson] = useState(null);
  const [showExport, setShowExport] = useState(false);

  const loadSchedule = useCallback(async () => {
    if (!entityType || entityId == null) return;
    setLoading(true);
    try {
      const startDate =
        viewMode === 'week' ? anchorDate : getFirstOfMonth(anchorDate);
      const { data } = await fetchSchedule({
        view_type: viewMode,
        start_date: formatDate(startDate),
        entity_type: entityType,
        entity_id: entityId,
      });
      setLessons(Array.isArray(data) ? data : []);
    } catch {
      toast.error('Не вдалося завантажити розклад');
    } finally {
      setLoading(false);
    }
  }, [entityType, entityId, viewMode, anchorDate]);

  useEffect(() => {
    loadSchedule();
  }, [loadSchedule]);

  const goToCurrent = () => {
    if (viewMode === 'week') setAnchorDate(getMonday(new Date()));
    else setAnchorDate(getFirstOfMonth(new Date()));
  };

  const goBack = () => {
    if (viewMode === 'week') {
      setAnchorDate((d) => { const n = new Date(d); n.setDate(n.getDate() - 7); return n; });
    } else {
      setAnchorDate((d) => new Date(d.getFullYear(), d.getMonth() - 1, 1));
    }
  };

  const goForward = () => {
    if (viewMode === 'week') {
      setAnchorDate((d) => { const n = new Date(d); n.setDate(n.getDate() + 7); return n; });
    } else {
      setAnchorDate((d) => new Date(d.getFullYear(), d.getMonth() + 1, 1));
    }
  };

  const switchView = (mode) => {
    if (mode === viewMode) return;
    setViewMode(mode);
    if (mode === 'week') setAnchorDate(getMonday(new Date()));
    else setAnchorDate(getFirstOfMonth(new Date()));
  };

  const btnBase =
    'inline-flex items-center gap-1 px-3 py-1.5 rounded text-sm font-medium transition-colors';

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      {/* Toolbar */}
      <div className="flex items-center gap-3 px-4 py-2.5 border-b border-slate-200 flex-wrap">
        {/* Navigation */}
        <div className="flex items-center gap-0.5">
          <button
            onClick={goBack}
            className="p-1.5 rounded hover:bg-slate-100 text-slate-500 transition-colors"
            aria-label="Previous"
          >
            <ChevronLeftIcon fontSize="small" />
          </button>
          <button
            onClick={goToCurrent}
            className="flex items-center gap-1 px-2.5 py-1.5 rounded text-xs font-semibold text-slate-600 hover:bg-slate-100 transition-colors"
          >
            <TodayIcon sx={{ fontSize: 14 }} />
            Сьогодні
          </button>
          <button
            onClick={goForward}
            className="p-1.5 rounded hover:bg-slate-100 text-slate-500 transition-colors"
            aria-label="Next"
          >
            <ChevronRightIcon fontSize="small" />
          </button>
        </div>

        <h2 className="flex-1 text-base font-semibold text-slate-800">
          {buildTitle(viewMode, anchorDate)}
        </h2>

        {/* Legend */}
        <div className="hidden sm:flex items-center gap-3 text-xs text-slate-500">
          <span className="flex items-center gap-1">
            <span className="w-3 h-3 rounded-sm bg-indigo-500 inline-block" />
            Теорія
          </span>
          <span className="flex items-center gap-1">
            <span className="w-3 h-3 rounded-sm bg-emerald-500 inline-block" />
            Практика
          </span>
        </div>

        {/* View switcher */}
        <div className="flex rounded-lg border border-slate-200 overflow-hidden text-sm">
          <button
            onClick={() => switchView('week')}
            className={`${btnBase} ${
              viewMode === 'week'
                ? 'bg-blue-600 text-white'
                : 'text-slate-600 hover:bg-slate-50'
            }`}
          >
            <CalendarViewWeekIcon sx={{ fontSize: 16 }} />
            Тиждень
          </button>
          <button
            onClick={() => switchView('month')}
            className={`${btnBase} border-l border-slate-200 ${
              viewMode === 'month'
                ? 'bg-blue-600 text-white'
                : 'text-slate-600 hover:bg-slate-50'
            }`}
          >
            <CalendarMonthIcon sx={{ fontSize: 16 }} />
            Місяць
          </button>
        </div>

        {/* Export button */}
        {entityType && entityId != null && (
          <button
            onClick={() => setShowExport(true)}
            className={`${btnBase} border border-slate-200 text-slate-600 hover:bg-slate-50`}
            title="Експортувати у PDF"
          >
            <FileDownloadIcon sx={{ fontSize: 16 }} />
            Завантажити
          </button>
        )}
      </div>

      {/* Content */}
      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 gap-3 text-slate-400">
          <div className="w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin" />
          <span className="text-sm">Завантаження розкладу…</span>
        </div>
      ) : viewMode === 'week' ? (
        <WeekView
          anchorDate={anchorDate}
          lessons={lessons}
          onLessonClick={setSelectedLesson}
          entityType={entityType}
        />
      ) : (
        <MonthView
          anchorDate={anchorDate}
          lessons={lessons}
          onLessonClick={setSelectedLesson}
          entityType={entityType}
        />
      )}

      {/* Event modal */}
      {selectedLesson && (
        <EventModal
          lesson={selectedLesson}
          entityType={entityType}
          userRole={user?.role}
          onClose={() => setSelectedLesson(null)}
          onUpdate={() => {
            setSelectedLesson(null);
            loadSchedule();
          }}
        />
      )}

      {/* Export modal */}
      {showExport && (
        <ExportModal
          entityType={entityType}
          entityId={entityId}
          onClose={() => setShowExport(false)}
        />
      )}
    </div>
  );
}
