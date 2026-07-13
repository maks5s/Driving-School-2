import { useRef, useEffect } from 'react';
import { formatDate, getLessonContent } from './scheduleUtils';

const HOUR_HEIGHT = 56;
const WORK_START = 7;
const WORK_END = 22;
const HOURS = Array.from({ length: WORK_END - WORK_START }, (_, i) => WORK_START + i);
const GRID_HEIGHT = HOURS.length * HOUR_HEIGHT;
const TOP_PADDING = 12;
const DAY_NAMES = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Нд'];

const parseTime = (t) => {
  const [h, m] = t.split(':').map(Number);
  return h * 60 + m;
};

const lessonTop = (startTime) =>
  ((parseTime(startTime) - WORK_START * 60) / 60) * HOUR_HEIGHT;

const lessonHeight = (startTime, endTime) =>
  ((parseTime(endTime) - parseTime(startTime)) / 60) * HOUR_HEIGHT;

const todayStr = formatDate(new Date());

export default function WeekView({ anchorDate, lessons, onLessonClick, entityType }) {
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = TOP_PADDING + (8 - WORK_START) * HOUR_HEIGHT - 16;
    }
  }, []);

  const weekDays = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(anchorDate);
    d.setDate(d.getDate() + i);
    return d;
  });

  const getDayLessons = (day) => {
    const ds = formatDate(day);
    return lessons.filter((l) => l.date === ds);
  };

  return (
    <div className="overflow-x-auto">
      <div style={{ minWidth: 640 }}>
        {/* Single scrollable container — header is sticky inside it, eliminating scrollbar-width mismatch */}
        <div ref={scrollRef} className="overflow-y-auto" style={{ maxHeight: '68vh' }}>
          {/* Day headers — sticky to top of scroll container */}
          <div className="flex border-b border-slate-200 bg-white sticky top-0 z-10">
            <div style={{ width: 52 }} className="shrink-0 border-r border-slate-200" />
            {weekDays.map((day, i) => {
              const ds = formatDate(day);
              const isToday = ds === todayStr;
              return (
                <div
                  key={i}
                  className={`flex-1 py-2 text-center border-l border-slate-100 ${i === 5 || i === 6 ? 'bg-slate-50' : ''}`}
                >
                  <p className="text-[10px] font-semibold uppercase tracking-widest text-slate-400 mb-0.5">
                    {DAY_NAMES[i]}
                  </p>
                  <span
                    className={`inline-flex items-center justify-center w-7 h-7 rounded-full text-sm font-semibold
                      ${isToday ? 'bg-blue-600 text-white' : 'text-slate-700'}`}
                  >
                    {day.getDate()}
                  </span>
                </div>
              );
            })}
          </div>

          {/* Grid body — TOP_PADDING gives room for the 7:00 label above the first line */}
          <div className="flex" style={{ paddingTop: TOP_PADDING }}>
            {/* Time column — absolutely-positioned labels from 7:00 to 22:00 */}
            <div
              style={{ width: 52, height: GRID_HEIGHT }}
              className="shrink-0 border-r border-slate-200 relative"
            >
              {[...HOURS, WORK_END].map((h) => (
                <span
                  key={h}
                  className="absolute right-2 text-[10px] text-slate-400 select-none leading-none"
                  style={{ top: (h - WORK_START) * HOUR_HEIGHT - 7 }}
                >
                  {String(h).padStart(2, '0')}:00
                </span>
              ))}
            </div>

            {/* Day columns */}
            {weekDays.map((day, i) => {
              const dayLessons = getDayLessons(day);
              return (
                <div
                  key={i}
                  className={`flex-1 relative border-l border-slate-100 ${i === 5 || i === 6 ? 'bg-slate-50/60' : ''}`}
                  style={{ height: GRID_HEIGHT }}
                >
                  {/* Hour lines — 7:00 through 22:00 */}
                  {[...HOURS, WORK_END].map((h) => (
                    <div
                      key={h}
                      className="absolute left-0 right-0 border-b border-slate-100"
                      style={{ top: (h - WORK_START) * HOUR_HEIGHT }}
                    />
                  ))}

                  {/* Lesson blocks */}
                  {dayLessons.map((lesson) => {
                    const top = lessonTop(lesson.start_time);
                    const height = Math.max(lessonHeight(lesson.start_time, lesson.end_time) - 2, 22);
                    const content = getLessonContent(lesson, entityType);
                    const isGroup = lesson.schedule_type === 'group';
                    return (
                      <div
                        key={lesson.id}
                        className={`absolute rounded-md cursor-pointer select-none overflow-hidden transition-opacity hover:opacity-80
                          ${isGroup ? 'bg-indigo-500' : 'bg-emerald-500'}`}
                        style={{ top, height, left: 2, right: 2 }}
                        onClick={() => onLessonClick(lesson)}
                      >
                        <div className="px-2 pt-1 h-full flex flex-col overflow-hidden">
                          {height > 30 && (
                            <p className="text-[11px] font-semibold text-white/80 leading-none mb-0.5 shrink-0">
                              {lesson.start_time.substring(0, 5)}–{lesson.end_time.substring(0, 5)}
                            </p>
                          )}
                          <p className="text-[12px] font-bold text-white leading-tight truncate shrink-0">
                            {content.primary}
                          </p>
                          {height > 44 && content.secondary && (
                            <p className="text-[11px] font-semibold text-white/80 leading-tight truncate mt-0.5 shrink-0">
                              {content.secondary}
                            </p>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
