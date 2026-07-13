export const formatInitials = (person) => {
  if (!person) return '';
  const fi = person.first_name?.charAt(0) || '';
  const pi = person.patronymic?.charAt(0) || '';
  return `${person.last_name} ${fi}.${pi ? pi + '.' : ''}`.trim();
};

export const formatFullName = (person) => {
  if (!person) return '';
  return [person.last_name, person.first_name, person.patronymic].filter(Boolean).join(' ');
};

export const getLessonContent = (lesson, entityType) => {
  if (lesson.schedule_type === 'group') {
    if (entityType === 'group') {
      return { primary: formatInitials(lesson.instructor) || '', secondary: lesson.cabinet?.name || '' };
    }
    if (entityType === 'cabinet') {
      return { primary: lesson.group_name || '', secondary: formatInitials(lesson.instructor) || '' };
    }
    return { primary: lesson.group_name || '', secondary: lesson.cabinet?.name || '' };
  }
  if (entityType === 'student') {
    return { primary: formatInitials(lesson.instructor), secondary: lesson.vehicle?.license_plate || '' };
  }
  if (entityType === 'vehicle') {
    return { primary: lesson.student_initials || '', secondary: formatInitials(lesson.instructor) || '' };
  }
  return { primary: lesson.student_initials || '', secondary: lesson.vehicle?.license_plate || '' };
};

export const formatDate = (date) => {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
};

export const getMonday = (date) => {
  const d = new Date(date);
  const day = d.getDay();
  const diff = d.getDate() - day + (day === 0 ? -6 : 1);
  d.setDate(diff);
  d.setHours(0, 0, 0, 0);
  return d;
};

export const addDuration = (startTime, durationStr) => {
  const [sh, sm] = startTime.split(':').map(Number);
  const [dh, dm] = durationStr.split(':').map(Number);
  const totalMins = sh * 60 + sm + dh * 60 + dm;
  const eh = Math.floor(totalMins / 60);
  const em = totalMins % 60;
  return `${String(eh).padStart(2, '0')}:${String(em).padStart(2, '0')}:00`;
};

export const formatDuration = (durationStr) => {
  if (!durationStr) return '';
  const [h, m] = durationStr.split(':').map(Number);
  if (m === 0) return `${h}г`;
  return h > 0 ? `${h}г ${m}хв` : `${m}хв`;
};
