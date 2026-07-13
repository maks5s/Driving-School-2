import { useState } from 'react';
import Dialog from '@mui/material/Dialog';
import DialogContent from '@mui/material/DialogContent';
import DialogActions from '@mui/material/DialogActions';
import IconButton from '@mui/material/IconButton';
import CloseIcon from '@mui/icons-material/Close';
import EditIcon from '@mui/icons-material/Edit';
import { toast } from 'react-toastify';
import {
  formatFullName,
  formatDuration,
  addDuration,
} from './scheduleUtils';
import {
  fetchGroupScheduleParams,
  updateGroupScheduleAdmin,
  updateGroupScheduleInstructor,
  fetchPracticeScheduleParams,
  updatePracticeScheduleAdmin,
  updatePracticeScheduleInstructor,
} from '../../api/schedule';

const Field = ({ label, value }) => (
  <div>
    <p className="text-[10px] font-semibold uppercase tracking-widest text-slate-400 mb-0.5">{label}</p>
    <p className="text-sm font-medium text-slate-800">{value || '—'}</p>
  </div>
);

const SelectField = ({ label, value, onChange, options, optionLabel, loading, disabled }) => (
  <div>
    <label className="block text-[10px] font-semibold uppercase tracking-widest text-slate-500 mb-1">
      {label}
    </label>
    {loading ? (
      <div className="h-9 flex items-center gap-2">
        <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
        <span className="text-xs text-slate-400">Завантаження…</span>
      </div>
    ) : (
      <select
        value={value ?? ''}
        onChange={(e) => onChange(e.target.value === '' ? null : Number(e.target.value))}
        disabled={disabled}
        className="w-full px-3 py-1.5 border border-slate-300 rounded text-sm bg-white
          focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-slate-100 disabled:text-slate-400"
      >
        <option value="">— Немає —</option>
        {options.map((opt) => (
          <option key={opt.id} value={opt.id}>
            {optionLabel(opt)}
          </option>
        ))}
      </select>
    )}
  </div>
);

export default function EventModal({ lesson, entityType, userRole, onClose, onUpdate }) {
  const isGroup = lesson.schedule_type === 'group';
  const canEdit = lesson.is_editable && userRole !== 'student';
  const isAdmin = userRole === 'admin';

  const [isEditing, setIsEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [loadingParams, setLoadingParams] = useState(false);

  const [editForm, setEditForm] = useState({
    date: lesson.date,
    start_time: lesson.start_time,
    cabinet_id: lesson.cabinet?.id ?? null,
    instructor_id: lesson.instructor?.id ?? null,
    vehicle_id: lesson.vehicle?.id ?? null,
  });

  const [params, setParams] = useState({
    start_times: [],
    cabinets: [],
    instructors: [],
    vehicles: [],
  });

  const fetchParams = async (form) => {
    setLoadingParams(true);
    try {
      let body;
      let data;
      if (isGroup) {
        body = {
          date: form.date,
          start_time: form.start_time || null,
          cabinet_id: isAdmin ? (form.cabinet_id ?? null) : (lesson.cabinet?.id ?? null),
          instructor_id: isAdmin ? (form.instructor_id ?? null) : (lesson.instructor?.id ?? null),
          other_schedules: null,
        };
        ({ data } = await fetchGroupScheduleParams(lesson.id, body));
        const newCabinets = data.cabinets || [];
        const newInstructors = data.instructors || [];
        setParams((p) => ({
          ...p,
          start_times: data.start_times || [],
          cabinets: newCabinets,
          instructors: newInstructors,
        }));
        if (isAdmin) {
          setEditForm((prev) => ({
            ...prev,
            cabinet_id: newCabinets.some((c) => c.id === prev.cabinet_id) ? prev.cabinet_id : null,
            instructor_id: newInstructors.some((i) => i.id === prev.instructor_id) ? prev.instructor_id : null,
          }));
        }
      } else {
        body = {
          date: form.date,
          start_time: form.start_time || null,
          vehicle_id: isAdmin ? (form.vehicle_id ?? null) : (lesson.vehicle?.id ?? null),
          instructor_id: isAdmin ? (form.instructor_id ?? null) : (lesson.instructor?.id ?? null),
          other_schedules: null,
        };
        ({ data } = await fetchPracticeScheduleParams(lesson.id, body));
        const newVehicles = data.vehicles || [];
        const newInstructors = data.instructors || [];
        setParams((p) => ({
          ...p,
          start_times: data.start_times || [],
          vehicles: newVehicles,
          instructors: newInstructors,
        }));
        if (isAdmin) {
          setEditForm((prev) => ({
            ...prev,
            vehicle_id: newVehicles.some((v) => v.id === prev.vehicle_id) ? prev.vehicle_id : null,
            instructor_id: newInstructors.some((i) => i.id === prev.instructor_id) ? prev.instructor_id : null,
          }));
        }
      }
    } catch {
      // axios interceptor shows toast
    } finally {
      setLoadingParams(false);
    }
  };

  const handleStartEdit = () => {
    setIsEditing(true);
    fetchParams({                                                                                                                                         
      date: editForm.date,
      start_time: editForm.start_time,
      cabinet_id: editForm.cabinet_id,
      instructor_id: editForm.instructor_id,
      vehicle_id: editForm.vehicle_id,
    }); 
  };

  const handleDateChange = (newDate) => {
    const newForm = { date: newDate, start_time: null, cabinet_id: null, instructor_id: null, vehicle_id: null };
    setEditForm(newForm);
    fetchParams(newForm);
  };

  const handleTimeChange = (newTime) => {
    const newForm = { ...editForm, start_time: newTime };
    setEditForm(newForm);
    fetchParams(newForm);
  };

  const handleCabinetChange = (newId) => {
    const newForm = { ...editForm, cabinet_id: newId };
    setEditForm(newForm);
    fetchParams(newForm);
  };

  const handleVehicleChange = (newId) => {
    const newForm = { ...editForm, vehicle_id: newId };
    setEditForm(newForm);
    fetchParams(newForm);
  };

  const handleInstructorChange = (newId) => {
    const newForm = { ...editForm, instructor_id: newId };
    setEditForm(newForm);
    fetchParams(newForm);
  };

  const handleSave = async () => {
    if (!editForm.date || !editForm.start_time) {
      toast.error('Дата та час початку обов\'язкові');
      return;
    }
    const endTime = addDuration(editForm.start_time, lesson.duration);
    setSaving(true);
    try {
      if (isGroup) {
        if (isAdmin) {
          await updateGroupScheduleAdmin(lesson.id, {
            date: editForm.date,
            start_time: editForm.start_time,
            end_time: endTime,
            cabinet_id: editForm.cabinet_id,
            instructor_id: editForm.instructor_id,
          });
        } else {
          await updateGroupScheduleInstructor(lesson.id, {
            date: editForm.date,
            start_time: editForm.start_time,
            end_time: endTime,
          });
        }
      } else {
        if (isAdmin) {
          await updatePracticeScheduleAdmin(lesson.id, {
            date: editForm.date,
            start_time: editForm.start_time,
            end_time: endTime,
            instructor_id: editForm.instructor_id,
            vehicle_id: editForm.vehicle_id,
          });
        } else {
          await updatePracticeScheduleInstructor(lesson.id, {
            date: editForm.date,
            start_time: editForm.start_time,
            end_time: endTime,
          });
        }
      }
      toast.success('Розклад оновлено');
      onUpdate();
    } catch {
      // axios interceptor shows toast
    } finally {
      setSaving(false);
    }
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
    setEditForm({
      date: lesson.date,
      start_time: lesson.start_time,
      cabinet_id: lesson.cabinet?.id ?? null,
      instructor_id: lesson.instructor?.id ?? null,
      vehicle_id: lesson.vehicle?.id ?? null,
    });
  };

  return (
    <Dialog
      open
      onClose={onClose}
      maxWidth="sm"
      fullWidth
      PaperProps={{ sx: { borderRadius: 2, overflow: 'hidden' } }}
    >
      {/* Header bar */}
      <div className={`px-5 py-3 flex items-center justify-between
        ${isGroup ? 'bg-indigo-600' : 'bg-emerald-600'}`}>
        <div className="flex items-center gap-2">
          <span className="text-white text-sm font-semibold">
            {isGroup ? 'Теоретичне заняття' : 'Практичне заняття'}
          </span>
          {lesson.is_editable && (
            <span className="text-xs px-2 py-0.5 bg-white/20 rounded-full text-white/90">
              Редагується
            </span>
          )}
        </div>
        <IconButton onClick={onClose} size="small" sx={{ color: 'white' }}>
          <CloseIcon fontSize="small" />
        </IconButton>
      </div>

      <DialogContent sx={{ pt: 2.5, pb: 1 }}>
        {!isEditing ? (
          /* Detail view */
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <Field label="Дата" value={lesson.date} />
              <Field
                label="Час"
                value={`${lesson.start_time.substring(0, 5)} – ${lesson.end_time.substring(0, 5)}`}
              />
              <Field label="Тривалість" value={formatDuration(lesson.duration)} />
              <Field label="Інструктор" value={formatFullName(lesson.instructor)} />
              {isGroup && (
                <>
                  <Field label="Група" value={lesson.group_name} />
                  <Field label="Кабінет" value={lesson.cabinet?.name} />
                </>
              )}
              {!isGroup && (
                <>
                  <Field label="Студент" value={lesson.student_initials} />
                  <Field
                    label="Транспортний засіб"
                    value={
                      lesson.vehicle
                        ? `${lesson.vehicle.brand} ${lesson.vehicle.model}`
                        : null
                    }
                  />
                  <Field label="Номерний знак" value={lesson.vehicle?.license_plate} />
                </>
              )}
            </div>
          </div>
        ) : (
          /* Edit form */
          <div className="space-y-4">
            {/* Date */}
            <div>
              <label className="block text-[10px] font-semibold uppercase tracking-widest text-slate-500 mb-1">
                Дата
              </label>
              <input
                type="date"
                value={editForm.date}
                onChange={(e) => handleDateChange(e.target.value)}
                className="w-full px-3 py-1.5 border border-slate-300 rounded text-sm
                  focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {/* Start time */}
            <div>
              <label className="block text-[10px] font-semibold uppercase tracking-widest text-slate-500 mb-1">
                Час початку
              </label>
              {loadingParams ? (
                <div className="h-9 flex items-center gap-2">
                  <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                  <span className="text-xs text-slate-400">Завантаження варіантів…</span>
                </div>
              ) : (
                <select
                  value={editForm.start_time ?? ''}
                  onChange={(e) => handleTimeChange(e.target.value || null)}
                  className="w-full px-3 py-1.5 border border-slate-300 rounded text-sm bg-white
                    focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">— Оберіть час —</option>
                  {params.start_times.map((t) => (
                    <option key={t} value={t}>
                      {t.substring(0, 5)}
                    </option>
                  ))}
                </select>
              )}
            </div>

            {/* Cabinet — admin + group */}
            {isAdmin && isGroup && (
              <SelectField
                label="Кабінет"
                value={editForm.cabinet_id}
                onChange={handleCabinetChange}
                options={params.cabinets}
                optionLabel={(c) => c.name}
                loading={loadingParams}
              />
            )}

            {/* Vehicle — admin + practice */}
            {isAdmin && !isGroup && (
              <SelectField
                label="Транспортний засіб"
                value={editForm.vehicle_id}
                onChange={handleVehicleChange}
                options={params.vehicles}
                optionLabel={(v) => `${v.brand} ${v.model} / ${v.license_plate}`}
                loading={loadingParams}
              />
            )}

            {/* Instructor — admin only */}
            {isAdmin && (
              <SelectField
                label="Інструктор"
                value={editForm.instructor_id}
                onChange={handleInstructorChange}
                options={params.instructors}
                optionLabel={(i) => `${i.last_name} ${i.first_name}`}
                loading={loadingParams}
              />
            )}
          </div>
        )}
      </DialogContent>

      <DialogActions sx={{ px: 2.5, pb: 2, gap: 1 }}>
        {!isEditing ? (
          <>
            <button
              onClick={onClose}
              className="px-4 py-1.5 rounded text-sm font-medium text-slate-600 hover:bg-slate-100 transition-colors"
            >
              Закрити
            </button>
            {canEdit && (
              <button
                onClick={handleStartEdit}
                className={`flex items-center gap-1.5 px-4 py-1.5 rounded text-sm font-medium text-white transition-colors
                  ${isGroup ? 'bg-indigo-600 hover:bg-indigo-700' : 'bg-emerald-600 hover:bg-emerald-700'}`}
              >
                <EditIcon fontSize="small" />
                Редагувати
              </button>
            )}
          </>
        ) : (
          <>
            <button
              onClick={handleCancelEdit}
              disabled={saving}
              className="px-4 py-1.5 rounded text-sm font-medium text-slate-600 hover:bg-slate-100 transition-colors disabled:opacity-50"
            >
              Скасувати
            </button>
            <button
              onClick={handleSave}
              disabled={saving || loadingParams}
              className="flex items-center gap-1.5 px-4 py-1.5 rounded text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 transition-colors disabled:opacity-50"
            >
              {saving && (
                <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
              )}
              Зберегти зміни
            </button>
          </>
        )}
      </DialogActions>
    </Dialog>
  );
}
