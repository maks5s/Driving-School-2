import { formatDate, getLessonContent } from './scheduleUtils';

const DAY_NAMES = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Нд'];
const todayStr = formatDate(new Date());

function LessonChip({ lesson, entityType, onClick }) {
  const content = getLessonContent(lesson, entityType);
  const isGroup = lesson.schedule_type === 'group';
  return (
    <button
      onClick={onClick}
      className={`w-full text-left px-1.5 py-0.5 rounded text-[11px] font-semibold truncate leading-tight
        ${isGroup ? 'bg-indigo-500 text-white hover:bg-indigo-600' : 'bg-emerald-500 text-white hover:bg-emerald-600'}
        transition-colors`}
    >
      {content.primary || content.secondary}
    </button>
  );
}

export default function MonthView({ anchorDate, lessons, onLessonClick, entityType }) {
  const year = anchorDate.getFullYear();
  const month = anchorDate.getMonth();
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const firstDow = new Date(year, month, 1).getDay();
  const offset = firstDow === 0 ? 6 : firstDow - 1; // Mon=0 … Sun=6
  const totalCells = Math.ceil((daysInMonth + offset) / 7) * 7;

  const cells = Array.from({ length: totalCells }, (_, idx) => {
    const dayNum = idx - offset + 1;
    if (dayNum < 1 || dayNum > daysInMonth) return { dayNum: null, date: null, lessons: [] };
    const date = formatDate(new Date(year, month, dayNum));
    const dayLessons = lessons
      .filter((l) => l.date === date)
      .sort((a, b) => a.start_time.localeCompare(b.start_time));
    return { dayNum, date, lessons: dayLessons };
  });

  return (
    <div className="overflow-x-auto">
      <div style={{ minWidth: 560 }}>
        {/* Day name headers */}
        <div className="grid grid-cols-7 border-b border-slate-200">
          {DAY_NAMES.map((d, i) => (
            <div
              key={d}
              className={`py-2 text-center text-[10px] font-semibold uppercase tracking-widest
                ${i >= 5 ? 'text-slate-400 bg-slate-50' : 'text-slate-400'}`}
            >
              {d}
            </div>
          ))}
        </div>

        {/* Calendar grid */}
        <div className="grid grid-cols-7">
          {cells.map((cell, idx) => {
            const colIdx = idx % 7;
            const isWeekend = colIdx >= 5;
            const isToday = cell.date === todayStr;
            return (
              <div
                key={idx}
                className={`min-h-24 border-b border-r border-slate-100 last:border-r-0 p-1.5
                  ${isWeekend ? 'bg-slate-50/70' : 'bg-white'}
                  ${!cell.dayNum ? 'bg-slate-50/40' : ''}`}
              >
                {cell.dayNum && (
                  <>
                    <div className="flex justify-end mb-1">
                      <span
                        className={`w-6 h-6 flex items-center justify-center rounded-full text-xs font-semibold
                          ${isToday ? 'bg-blue-600 text-white' : 'text-slate-600'}`}
                      >
                        {cell.dayNum}
                      </span>
                    </div>
                    <div className="space-y-0.5">
                      {cell.lessons.map((lesson) => (
                        <LessonChip
                          key={lesson.id}
                          lesson={lesson}
                          entityType={entityType}
                          onClick={() => onLessonClick(lesson)}
                        />
                      ))}
                    </div>
                  </>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
