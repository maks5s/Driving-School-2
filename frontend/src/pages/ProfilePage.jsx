import { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import Header from '../components/Header';
import { useAuth } from '../contexts/AuthContext';
import {
  getAdminMe,
  getStudentMe,
  getInstructorMe,
  updateMe,
  changePassword as changePasswordApi,
  getUserByEmail,
} from '../api/users';
import AccountCircleIcon from '@mui/icons-material/AccountCircle';
import EditIcon from '@mui/icons-material/Edit';
import LockIcon from '@mui/icons-material/Lock';
import Visibility from '@mui/icons-material/Visibility';
import VisibilityOff from '@mui/icons-material/VisibilityOff';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import CancelIcon from '@mui/icons-material/Cancel';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const today = new Date();
const maxDate = new Date(
  today.getFullYear() - 16,
  today.getMonth(),
  today.getDate()
).toISOString().split('T')[0];

function fieldCls(hasError) {
  return (
    'w-full px-3 py-2.5 border rounded-lg text-sm text-slate-800 bg-white outline-none transition ' +
    (hasError
      ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

const validate = {
  email(val) {
    if (!val) return 'Email обов\'язковий';
    if (val.length > 255) return 'Email не повинен перевищувати 255 символів';
    if (!EMAIL_RE.test(val)) return 'Невірний формат email';
    return '';
  },
  firstName(val) {
    if (!val) return 'Ім\'я обов\'язкове';
    if (val.length > 50) return 'Ім\'я не повинно перевищувати 50 символів';
    return '';
  },
  lastName(val) {
    if (!val) return 'Прізвище обов\'язкове';
    if (val.length > 50) return 'Прізвище не повинно перевищувати 50 символів';
    return '';
  },
  patronymic(val) {
    if (val && val.length > 50) return 'По батькові не повинно перевищувати 50 символів';
    return '';
  },
  birthday(val) {
    if (!val) return 'Дата народження обов\'язкова';
    const minDate = new Date();
    minDate.setFullYear(minDate.getFullYear() - 16);
    if (new Date(val) > minDate) return 'Вам повинно бути не менше 16 років';
    return '';
  },
};

const ROLE_LABELS = { admin: 'Адміністратор', instructor: 'Інструктор', student: 'Студент' };
const ROLE_COLORS = {
  admin: 'bg-purple-100 text-purple-800',
  instructor: 'bg-green-100 text-green-800',
  student: 'bg-blue-100 text-blue-800',
};

function formatDate(dateStr) {
  if (!dateStr) return '—';
  const [y, m, d] = dateStr.split('-').map(Number);
  return new Date(y, m - 1, d).toLocaleDateString('uk-UA', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });
}

const EMPTY_EDIT_ERRORS = { email: '', firstName: '', lastName: '', patronymic: '', birthday: '' };
const EMPTY_PWD_ERRORS = { oldPassword: '', newPassword: '', confirmPassword: '' };

// ─── Sub-components ──────────────────────────────────────────────────────────

function InfoRow({ label, value, wide }) {
  return (
    <div className={wide ? 'sm:col-span-2' : ''}>
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-400 mb-0.5">{label}</p>
      <p className="text-sm text-slate-800 font-medium break-all">{value || '—'}</p>
    </div>
  );
}

function StudyStatusBadge({ passed, label }) {
  return passed ? (
    <span className="inline-flex items-center gap-1 text-xs font-medium text-green-700 bg-green-50 border border-green-200 px-2 py-0.5 rounded-full">
      <CheckCircleIcon sx={{ fontSize: 12 }} />
      {label} завершено
    </span>
  ) : (
    <span className="inline-flex items-center gap-1 text-xs font-medium text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-full">
      <CancelIcon sx={{ fontSize: 12 }} />
      {label} в процесі
    </span>
  );
}

function StudentSection({ profile }) {
  const plans = profile.study_plans || [];
  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
      <div className="px-6 py-4 border-b border-slate-100">
        <h2 className="text-base font-semibold text-slate-800">Навчальні плани</h2>
      </div>
      {plans.length === 0 ? (
        <div className="px-6 py-8 text-center text-slate-400 text-sm">Навчальних планів ще немає.</div>
      ) : (
        <div className="divide-y divide-slate-50">
          {plans.map((plan) => (
            <div key={plan.id} className="px-6 py-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-slate-800">{plan.category_transmission_name}</p>
                <p className="text-xs text-slate-500 mt-0.5">Група: {plan.group_name}</p>
              </div>
              <div className="flex flex-wrap gap-2">
                <StudyStatusBadge passed={plan.passed_theory} label="Теорія" />
                <StudyStatusBadge passed={plan.passed_practice} label="Практика" />
                {!plan.passed_practice && (
                  plan.has_practice_schedule ? (
                    <span className="inline-flex items-center text-xs font-medium text-blue-700 bg-blue-50 border border-blue-200 px-2 py-0.5 rounded-full">
                      Розклад є
                    </span>
                  ) : (
                    <span className="inline-flex items-center text-xs font-medium text-slate-500 bg-slate-50 border border-slate-200 px-2 py-0.5 rounded-full">
                      Без розкладу
                    </span>
                  )
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function InstructorSection({ profile }) {
  const quals = profile.qualifications || [];
  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
      <div className="px-6 py-4 border-b border-slate-100">
        <h2 className="text-base font-semibold text-slate-800">Кваліфікації викладача</h2>
      </div>
      {quals.length === 0 ? (
        <div className="px-6 py-8 text-center text-slate-400 text-sm">Кваліфікацій ще не призначено.</div>
      ) : (
        <div className="px-6 py-5 flex flex-wrap gap-2">
          {quals.map((q) => (
            <span
              key={`${q.category_id}-${q.transmission_id}`}
              className="inline-flex items-center text-sm font-medium text-blue-800 bg-blue-50 border border-blue-200 px-3 py-1.5 rounded-lg"
            >
              {q.category_transmission_name}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

// ─── Main page ───────────────────────────────────────────────────────────────

export default function ProfilePage() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [pageLoading, setPageLoading] = useState(true);
  const [activeForm, setActiveForm] = useState(null); // 'edit' | 'password' | null

  const [editData, setEditData] = useState({ email: '', firstName: '', lastName: '', patronymic: '', birthday: '' });
  const [editErrors, setEditErrors] = useState(EMPTY_EDIT_ERRORS);
  const [editLoading, setEditLoading] = useState(false);

  const [pwdData, setPwdData] = useState({ oldPassword: '', newPassword: '', confirmPassword: '' });
  const [pwdErrors, setPwdErrors] = useState(EMPTY_PWD_ERRORS);
  const [pwdLoading, setPwdLoading] = useState(false);
  const [showOld, setShowOld] = useState(false);
  const [showNew, setShowNew] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);

  useEffect(() => {
    fetchProfile();
  }, []);

  async function fetchProfile() {
    setPageLoading(true);
    try {
      let res;
      if (user?.role === 'admin') res = await getAdminMe();
      else if (user?.role === 'student') res = await getStudentMe();
      else if (user?.role === 'instructor') res = await getInstructorMe();
      if (res) setProfile(res.data);
    } catch {
      // error shown by interceptor
    } finally {
      setPageLoading(false);
    }
  }

  function openEditForm() {
    setEditData({
      email: profile.email,
      firstName: profile.first_name,
      lastName: profile.last_name,
      patronymic: profile.patronymic || '',
      birthday: profile.birthday,
    });
    setEditErrors(EMPTY_EDIT_ERRORS);
    setActiveForm('edit');
  }

  function openPasswordForm() {
    setPwdData({ oldPassword: '', newPassword: '', confirmPassword: '' });
    setPwdErrors(EMPTY_PWD_ERRORS);
    setShowOld(false);
    setShowNew(false);
    setShowConfirm(false);
    setActiveForm('password');
  }

  function closeForm() {
    setActiveForm(null);
  }

  function handleEditFieldChange(field, value) {
    setEditData((prev) => ({ ...prev, [field]: value }));
    setEditErrors((prev) => ({ ...prev, [field]: validate[field] ? validate[field](value) : '' }));
  }

  function handlePwdFieldChange(field, value) {
    const val = value.replace(/[\s/]/g, '');
    setPwdData((prev) => ({ ...prev, [field]: val }));
    setPwdErrors((prev) => {
      const next = { ...prev };
      if (field === 'oldPassword') {
        next.oldPassword =
          !val ? 'Поточний пароль обов\'язковий'
          : val.length < 4 ? 'Пароль повинен містити не менше 4 символів'
          : val.length > 60 ? 'Пароль не повинен перевищувати 60 символів'
          : '';
      } else if (field === 'newPassword') {
        next.newPassword =
          !val ? 'Новий пароль обов\'язковий'
          : val.length < 4 ? 'Пароль повинен містити не менше 4 символів'
          : val.length > 60 ? 'Пароль не повинен перевищувати 60 символів'
          : '';
        if (pwdData.confirmPassword) {
          next.confirmPassword = pwdData.confirmPassword !== val ? 'Паролі не збігаються' : '';
        }
      } else if (field === 'confirmPassword') {
        next.confirmPassword = !val ? 'Будь ласка, підтвердьте новий пароль' : val !== pwdData.newPassword ? 'Паролі не збігаються' : '';
      }
      return next;
    });
  }

  async function handleSaveProfile(e) {
    e.preventDefault();
    const errs = {
      email: validate.email(editData.email),
      firstName: validate.firstName(editData.firstName),
      lastName: validate.lastName(editData.lastName),
      patronymic: validate.patronymic(editData.patronymic),
      birthday: validate.birthday(editData.birthday),
    };
    setEditErrors(errs);
    if (Object.values(errs).some(Boolean)) return;

    setEditLoading(true);
    try {
      if (editData.email !== profile.email) {
        try {
          await getUserByEmail(editData.email);
          setEditErrors((prev) => ({ ...prev, email: 'Цей email вже зайнятий' }));
          return;
        } catch (err) {
          if (err.response?.status !== 404) return;
        }
      }

      const res = await updateMe({
        email: editData.email,
        first_name: editData.firstName.trim(),
        last_name: editData.lastName.trim(),
        patronymic: editData.patronymic.trim() || null,
        birthday: editData.birthday,
      });
      setProfile((prev) => ({ ...prev, ...res.data }));
      setActiveForm(null);
      toast.success('Профіль оновлено!');
    } catch {
      // error shown by interceptor
    } finally {
      setEditLoading(false);
    }
  }

  async function handleChangePassword(e) {
    e.preventDefault();
    const errs = {
      oldPassword: pwdData.oldPassword ? '' : 'Поточний пароль обов\'язковий',
      newPassword:
        !pwdData.newPassword ? 'Новий пароль обов\'язковий'
        : pwdData.newPassword.length < 4 ? 'Пароль повинен містити не менше 4 символів'
        : pwdData.newPassword.length > 60 ? 'Пароль не повинен перевищувати 60 символів'
        : '',
      confirmPassword:
        !pwdData.confirmPassword ? 'Будь ласка, підтвердьте новий пароль'
        : pwdData.confirmPassword !== pwdData.newPassword ? 'Паролі не збігаються'
        : '',
    };
    setPwdErrors(errs);
    if (Object.values(errs).some(Boolean)) return;

    setPwdLoading(true);
    try {
      await changePasswordApi({
        old_password: pwdData.oldPassword.trim(),
        new_password: pwdData.newPassword.trim(),
      });
      setActiveForm(null);
      toast.success('Пароль змінено!');
    } catch (error) {
      if (error.response?.status === 403) setPwdErrors({ oldPassword: error.response.data?.detail });
      else toast.error(error.response.data?.detail);
    } finally {
      setPwdLoading(false);
    }
  }

  const role = user?.role;
  const fullName = profile
    ? [profile.last_name, profile.first_name, profile.patronymic].filter(Boolean).join(' ')
    : '';

  if (pageLoading) {
    return (
      <div className="min-h-screen flex flex-col">
        <Header />
        <main className="flex-1 flex items-center justify-center">
          <div className="flex flex-col items-center gap-3 text-slate-500">
            <div className="w-10 h-10 border-4 border-blue-200 border-t-blue-700 rounded-full animate-spin" />
            <p className="text-sm">Завантаження профілю…</p>
          </div>
        </main>
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="min-h-screen flex flex-col">
        <Header />
        <main className="flex-1 flex items-center justify-center">
          <p className="text-slate-500 text-sm">Не вдалося завантажити профіль.</p>
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Header />
      <main className="flex-1 py-8 px-4">
        <div className="max-w-3xl mx-auto flex flex-col gap-6">

          {/* Profile header */}
          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 px-6 py-6 flex items-center gap-5">
            <div className="w-16 h-16 rounded-full bg-blue-100 flex items-center justify-center shrink-0">
              <AccountCircleIcon sx={{ fontSize: 48, color: '#1d4ed8' }} />
            </div>
            <div className="min-w-0">
              <h1 className="text-xl font-bold text-slate-900 truncate">{fullName || '—'}</h1>
              <p className="text-sm text-slate-500 mt-0.5 break-all">{profile.email}</p>
              <span className={`mt-2 inline-block text-xs font-semibold px-2.5 py-0.5 rounded-full ${ROLE_COLORS[role] || 'bg-gray-100 text-gray-700'}`}>
                {ROLE_LABELS[role] || role}
              </span>
            </div>
          </div>

          {/* Personal Information card */}
          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
            <div className="px-6 py-4 border-b border-slate-100 flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-base font-semibold text-slate-800">Особиста інформація</h2>
              <div className="flex gap-2">
                <button
                  onClick={activeForm === 'edit' ? closeForm : openEditForm}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition
                    ${activeForm === 'edit'
                      ? 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                      : 'bg-blue-700 text-white hover:bg-blue-800 active:scale-[0.98]'
                    }`}
                >
                  <EditIcon sx={{ fontSize: 14 }} />
                  {activeForm === 'edit' ? 'Скасувати' : 'Редагувати профіль'}
                </button>
                <button
                  onClick={activeForm === 'password' ? closeForm : openPasswordForm}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition
                    ${activeForm === 'password'
                      ? 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                      : 'bg-slate-800 text-white hover:bg-slate-900 active:scale-[0.98]'
                    }`}
                >
                  <LockIcon sx={{ fontSize: 14 }} />
                  {activeForm === 'password' ? 'Скасувати' : 'Змінити пароль'}
                </button>
              </div>
            </div>

            {/* Read-only info or edit form */}
            {activeForm === 'edit' ? (
              <form onSubmit={handleSaveProfile} className="px-6 py-5 flex flex-col gap-4" noValidate>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-1">
                  <div className="sm:col-span-2 flex flex-col gap-1.5">
                    <label className="text-sm font-medium text-gray-700">Email</label>
                    <input
                      type="email"
                      className={fieldCls(!!editErrors.email)}
                      value={editData.email}
                      onChange={(e) => handleEditFieldChange('email', e.target.value.replace(/[\s/]/g, ''))}
                      maxLength={255}
                      required
                    />
                    <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.email}</p>
                  </div>

                  <div className="flex flex-col gap-1.5">
                    <label className="text-sm font-medium text-gray-700">Прізвище</label>
                    <input
                      type="text"
                      className={fieldCls(!!editErrors.lastName)}
                      value={editData.lastName}
                      onChange={(e) => handleEditFieldChange('lastName', e.target.value.trimStart())}
                      maxLength={50}
                      required
                    />
                    <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.lastName}</p>
                  </div>

                  <div className="flex flex-col gap-1.5">
                    <label className="text-sm font-medium text-gray-700">Ім'я</label>
                    <input
                      type="text"
                      className={fieldCls(!!editErrors.firstName)}
                      value={editData.firstName}
                      onChange={(e) => handleEditFieldChange('firstName', e.target.value.trimStart())}
                      maxLength={50}
                      required
                    />
                    <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.firstName}</p>
                  </div>

                  <div className="flex flex-col gap-1.5">
                    <label className="text-sm font-medium text-gray-700">
                      По батькові <span className="text-xs font-normal text-gray-400">(необов'язково)</span>
                    </label>
                    <input
                      type="text"
                      className={fieldCls(!!editErrors.patronymic)}
                      value={editData.patronymic}
                      onChange={(e) => handleEditFieldChange('patronymic', e.target.value.trimStart())}
                      maxLength={50}
                    />
                    <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.patronymic}</p>
                  </div>

                  <div className="flex flex-col gap-1.5">
                    <label className="text-sm font-medium text-gray-700">
                      Дата народження <span className="text-xs font-normal text-gray-400">(мін. вік 16)</span>
                    </label>
                    <input
                      type="date"
                      className={fieldCls(!!editErrors.birthday)}
                      value={editData.birthday}
                      onChange={(e) => handleEditFieldChange('birthday', e.target.value)}
                      max={maxDate}
                      required
                    />
                    <p className="text-xs text-red-500 min-h-[1rem]">{editErrors.birthday}</p>
                  </div>
                </div>

                <div className="flex gap-3 pt-1">
                  <button
                    type="button"
                    onClick={closeForm}
                    disabled={editLoading}
                    className="w-28 inline-flex items-center justify-center py-2.5 border-2 border-slate-300 text-slate-700 rounded-lg text-sm font-semibold transition hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Скасувати
                  </button>
                  <button
                    type="submit"
                    disabled={editLoading}
                    className="w-28 inline-flex items-center justify-center py-2.5 bg-blue-700 text-white rounded-lg text-sm font-semibold transition hover:bg-blue-800 active:scale-[0.98] disabled:bg-blue-300 disabled:cursor-not-allowed"
                  >
                    {editLoading ? 'Збереження…' : 'Зберегти'}
                  </button>
                </div>
              </form>
            ) : (
              <div className="px-6 py-5 grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-5">
                <InfoRow label="Email" value={profile.email} wide />
                <InfoRow label="Прізвище" value={profile.last_name} />
                <InfoRow label="Ім'я" value={profile.first_name} />
                <InfoRow label="По батькові" value={profile.patronymic || '—'} />
                <InfoRow label="Дата народження" value={formatDate(profile.birthday)} />
              </div>
            )}

            {/* Change password form */}
            {activeForm === 'password' && (
              <div className="border-t border-slate-100 px-6 py-5">
                <h3 className="text-sm font-semibold text-slate-700 mb-4">Змінити пароль</h3>
                <form onSubmit={handleChangePassword} className="flex flex-col gap-4" noValidate>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-1">
                    <div className="sm:col-span-2 flex flex-col gap-1.5">
                      <label className="text-sm font-medium text-gray-700">Поточний пароль</label>
                      <div className="relative">
                        <input
                          type={showOld ? 'text' : 'password'}
                          className={fieldCls(!!pwdErrors.oldPassword) + ' pr-10'}
                          value={pwdData.oldPassword}
                          onChange={(e) => handlePwdFieldChange('oldPassword', e.target.value)}
                          autoComplete="current-password"
                          maxLength={60}
                          required
                        />
                        <button
                          type="button"
                          tabIndex={-1}
                          onClick={() => setShowOld((v) => !v)}
                          className="absolute inset-y-0 right-0 flex items-center px-3 text-gray-400 hover:text-gray-600 transition-colors"
                        >
                          {showOld ? <VisibilityOff fontSize="small" color="primary" /> : <Visibility fontSize="small" color="primary" />}
                        </button>
                      </div>
                      <p className="text-xs text-red-500 min-h-[1rem]">{pwdErrors.oldPassword}</p>
                    </div>

                    <div className="flex flex-col gap-1.5">
                      <label className="text-sm font-medium text-gray-700">Новий пароль</label>
                      <div className="relative">
                        <input
                          type={showNew ? 'text' : 'password'}
                          className={fieldCls(!!pwdErrors.newPassword) + ' pr-10'}
                          value={pwdData.newPassword}
                          onChange={(e) => handlePwdFieldChange('newPassword', e.target.value)}
                          autoComplete="new-password"
                          maxLength={60}
                          required
                        />
                        <button
                          type="button"
                          tabIndex={-1}
                          onClick={() => setShowNew((v) => !v)}
                          className="absolute inset-y-0 right-0 flex items-center px-3 text-gray-400 hover:text-gray-600 transition-colors"
                        >
                          {showNew ? <VisibilityOff fontSize="small" color="primary" /> : <Visibility fontSize="small" color="primary" />}
                        </button>
                      </div>
                      <p className="text-xs text-red-500 min-h-[1rem]">{pwdErrors.newPassword}</p>
                    </div>

                    <div className="flex flex-col gap-1.5">
                      <label className="text-sm font-medium text-gray-700">Підтвердьте новий пароль</label>
                      <div className="relative">
                        <input
                          type={showConfirm ? 'text' : 'password'}
                          className={fieldCls(!!pwdErrors.confirmPassword) + ' pr-10'}
                          value={pwdData.confirmPassword}
                          onChange={(e) => handlePwdFieldChange('confirmPassword', e.target.value)}
                          autoComplete="new-password"
                          maxLength={60}
                          required
                        />
                        <button
                          type="button"
                          tabIndex={-1}
                          onClick={() => setShowConfirm((v) => !v)}
                          className="absolute inset-y-0 right-0 flex items-center px-3 text-gray-400 hover:text-gray-600 transition-colors"
                        >
                          {showConfirm ? <VisibilityOff fontSize="small" color="primary" /> : <Visibility fontSize="small" color="primary" />}
                        </button>
                      </div>
                      <p className="text-xs text-red-500 min-h-[1rem]">{pwdErrors.confirmPassword}</p>
                    </div>
                  </div>

                  <div className="flex gap-3 pt-1">
                    <button
                      type="button"
                      onClick={closeForm}
                      disabled={pwdLoading}
                      className="w-28 inline-flex items-center justify-center py-2.5 border-2 border-slate-300 text-slate-700 rounded-lg text-sm font-semibold transition hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      Скасувати
                    </button>
                    <button
                      type="submit"
                      disabled={pwdLoading}
                      className="w-28 inline-flex items-center justify-center py-2.5 bg-slate-800 text-white rounded-lg text-sm font-semibold transition hover:bg-slate-900 active:scale-[0.98] disabled:bg-slate-400 disabled:cursor-not-allowed"
                    >
                      {pwdLoading ? 'Збереження…' : 'Зберегти'}
                    </button>
                  </div>
                </form>
              </div>
            )}
          </div>

          {/* Role-specific section */}
          {role === 'student' && <StudentSection profile={profile} />}
          {role === 'instructor' && <InstructorSection profile={profile} />}

        </div>
      </main>
    </div>
  );
}
