import { useState, useEffect } from 'react';
import Select from 'react-select';
import Header from '../components/Header';
import ScheduleGrid from '../components/schedule/ScheduleGrid';
import { getAllStudents, getAllInstructors, getAllGroups, getAllCabinets, getAllVehicles } from '../api/entities';
import { toast } from 'react-toastify';

const ENTITY_TYPES = [
  { value: 'student', label: 'Студенти' },
  { value: 'instructor', label: 'Інструктори' },
  { value: 'group', label: 'Групи' },
  { value: 'cabinet', label: 'Кабінети' },
  { value: 'vehicle', label: 'Транспорт' },
];

const FETCH_FN = {
  student: getAllStudents,
  instructor: getAllInstructors,
  group: getAllGroups,
  cabinet: getAllCabinets,
  vehicle: getAllVehicles,
};

const getEntityLabel = (entity, entityType) => {
  if (entityType === 'student' || entityType === 'instructor') {
    return [entity.last_name, entity.first_name, entity.patronymic].filter(Boolean).join(' ');
  }
  if (entityType === 'group' || entityType === 'cabinet') {
    return entity.name;
  }
  if (entityType === 'vehicle') {
    return `${entity.brand} ${entity.model} — ${entity.license_plate}`;
  }
  return String(entity.id);
};

const selectStyles = {
  control: (base, state) => ({
    ...base,
    borderColor: state.isFocused ? '#3b82f6' : '#cbd5e1',
    boxShadow: state.isFocused ? '0 0 0 2px rgba(59,130,246,0.25)' : 'none',
    borderRadius: 8,
    minHeight: 38,
    fontSize: 14,
    '&:hover': { borderColor: '#94a3b8' },
  }),
  option: (base, state) => ({
    ...base,
    fontSize: 14,
    backgroundColor: state.isSelected ? '#2563eb' : state.isFocused ? '#f1f5f9' : 'white',
    color: state.isSelected ? 'white' : '#1e293b',
    cursor: 'pointer',
  }),
  placeholder: (base) => ({ ...base, color: '#94a3b8' }),
  singleValue: (base) => ({ ...base, color: '#1e293b' }),
  menu: (base) => ({ ...base, borderRadius: 8, boxShadow: '0 4px 16px rgba(0,0,0,0.10)', border: '1px solid #e2e8f0', overflow: 'hidden' }),
  menuList: (base) => ({ ...base, padding: 4 }),
  clearIndicator: (base) => ({ ...base, cursor: 'pointer' }),
  menuPortal: (base) => ({ ...base, zIndex: 9999 }),
};

export default function AdminSchedulePage() {
  const [entityType, setEntityType] = useState(ENTITY_TYPES[0]);
  const [entities, setEntities] = useState([]);
  const [loadingList, setLoadingList] = useState(false);
  const [selectedOption, setSelectedOption] = useState(null);
  const [scheduleTarget, setScheduleTarget] = useState(null);

  useEffect(() => {
    setLoadingList(true);
    FETCH_FN[entityType.value]()
      .then(({ data }) => setEntities(Array.isArray(data) ? data : []))
      .catch(() => toast.error('Не вдалося завантажити список'))
      .finally(() => setLoadingList(false));
  }, [entityType]);

  const entityOptions = entities.map((e) => ({
    value: e.id,
    label: getEntityLabel(e, entityType.value),
  }));

  const handleTypeChange = (opt) => {
    if (!opt) return;
    setEntityType(opt);
    setSelectedOption(null);
    setScheduleTarget(null);
  };

  const handleEntitySelect = (opt) => {
    setSelectedOption(opt);
    setScheduleTarget(opt ? { type: entityType.value, id: opt.value } : null);
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Header />
      <div className="max-w-screen-xl mx-auto px-4 py-3 space-y-4">

        <div className="flex items-center justify-between mb-3 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Розклад</h1>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
          <div className="flex gap-3 items-center">
            <div className="w-44 shrink-0">
              <Select
                options={ENTITY_TYPES}
                value={entityType}
                onChange={handleTypeChange}
                isSearchable={false}
                styles={selectStyles}
                menuPortalTarget={document.body}
                menuPosition="fixed"
              />
            </div>
            <div className="flex-1">
              <Select
                options={entityOptions}
                value={selectedOption}
                onChange={handleEntitySelect}
                isLoading={loadingList}
                isClearable
                placeholder={
                  loadingList
                    ? 'Завантаження…'
                    : `Пошук: ${entityType.label.toLowerCase()}…`
                }
                noOptionsMessage={() => 'Не знайдено'}
                styles={selectStyles}
                menuPortalTarget={document.body}
                menuPosition="fixed"
              />
            </div>
          </div>
        </div>

        {scheduleTarget && (
          <ScheduleGrid
            entityType={scheduleTarget.type}
            entityId={scheduleTarget.id}
          />
        )}
      </div>
    </div>
  );
}
