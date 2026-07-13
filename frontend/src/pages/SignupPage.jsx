import { useState } from 'react';
import { Link, useNavigate, Navigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { register } from '../api/auth';
import { getUserByEmail } from '../api/users';
import { useAuth } from '../contexts/AuthContext';
import Visibility from '@mui/icons-material/Visibility';
import VisibilityOff from '@mui/icons-material/VisibilityOff';
import Header from '../components/Header';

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
  password(val) {
    if (!val) return 'Пароль обов\'язковий';
    if (val.length < 4) return 'Пароль повинен містити не менше 4 символів';
    if (val.length > 60) return 'Пароль не повинен перевищувати 60 символів';
    return '';
  },
  confirm(val, pwd) {
    if (!val) return 'Будь ласка, підтвердьте пароль';
    if (val !== pwd) return 'Паролі не збігаються';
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
    if (val.length > 50) return 'По батькові не повинно перевищувати 50 символів';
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

const EMPTY1 = { email: '', password: '', confirm: '' };
const EMPTY2 = { firstName: '', lastName: '', patronymic: '', birthday: '' };

export default function SignupPage() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [errors1, setErrors1] = useState(EMPTY1);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);

  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [patronymic, setPatronymic] = useState('');
  const [birthday, setBirthday] = useState('');
  const [errors2, setErrors2] = useState(EMPTY2);

  if (user) return <Navigate to="/" replace />;

  // ── Step 1 handlers ──────────────────────────────────────────────────────────

  const handleEmailChange = (e) => {
    const val = e.target.value.replace(/[\s/]/g, '');
    setEmail(val);
    setErrors1((prev) => ({ ...prev, email: validate.email(val) }));
  };

  const handlePasswordChange = (e) => {
    const val = e.target.value.replace(/[\s/]/g, '');
    setPassword(val);
    setErrors1((prev) => ({
      ...prev,
      password: validate.password(val),
      confirm: confirm ? validate.confirm(confirm, val) : prev.confirm,
    }));
  };

  const handleConfirmChange = (e) => {
    const val = e.target.value.replace(/[\s/]/g, '');
    setConfirm(val);
    setErrors1((prev) => ({ ...prev, confirm: validate.confirm(val, password) }));
  };

  const handleStep1 = async (e) => {
    e.preventDefault();
    const errs = {
      email: validate.email(email),
      password: validate.password(password),
      confirm: validate.confirm(confirm, password),
    };
    setErrors1(errs);
    if (errs.email || errs.password || errs.confirm) return;

    setLoading(true);
    try {
      await getUserByEmail(email);
      setErrors1((prev) => ({ ...prev, email: 'Цей email вже зайнятий' }));
    } catch (error) {
      if (error.response?.status === 404) setStep(2);
    } finally {
      setLoading(false);
    }
  };

  // ── Step 2 handlers ──────────────────────────────────────────────────────────

  const handleLastNameChange = (e) => {
    const val = e.target.value;
    setLastName(val);
    setErrors2((prev) => ({ ...prev, lastName: validate.lastName(val) }));
  };

  const handleFirstNameChange = (e) => {
    const val = e.target.value;
    setFirstName(val);
    setErrors2((prev) => ({ ...prev, firstName: validate.firstName(val) }));
  };

  const handlePatronymicChange = (e) => {
    const val = e.target.value;
    setPatronymic(val);
    setErrors2((prev) => ({ ...prev, patronymic: validate.patronymic(val) }));
  };

  const handleBirthdayChange = (e) => {
    const val = e.target.value;
    setBirthday(val);
    setErrors2((prev) => ({ ...prev, birthday: validate.birthday(val) }));
  };

  const handleStep2 = async (e) => {
    e.preventDefault();
    const errs = {
      firstName: validate.firstName(firstName),
      lastName: validate.lastName(lastName),
      patronymic: validate.patronymic(patronymic),
      birthday: validate.birthday(birthday),
    };
    setErrors2(errs);
    if (errs.firstName || errs.lastName || errs.patronymic || errs.birthday) return;

    setLoading(true);
    try {
      await register({
        email,
        password,
        first_name: firstName.trim(),
        last_name: lastName.trim(),
        patronymic: patronymic.trim() || null,
        birthday,
      });
      toast.success('Реєстрація успішна! Перевірте email для підтвердження акаунту.');
      navigate('/login');
    } catch {
      // error shown by interceptor
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-1 flex items-center justify-center bg-gradient-to-br from-blue-50 to-blue-100 p-6">
      <div className="bg-white rounded-2xl shadow-lg px-8 py-10 w-full max-w-sm">
        {/* Step indicator */}
        <div className="flex items-center justify-center mb-4">
          <span className={`w-3 h-3 rounded-full transition-colors ${step >= 1 ? 'bg-blue-700' : 'bg-slate-300'}`} />
          <span className="w-10 h-0.5 bg-slate-300" />
          <span className={`w-3 h-3 rounded-full transition-colors ${step >= 2 ? 'bg-blue-700' : 'bg-slate-300'}`} />
        </div>

        <h1 className="text-2xl font-bold text-blue-900 mb-1 text-center">Реєстрація</h1>
        <p className="text-center text-sm text-slate-500 mb-6">Крок {step} з 2</p>

        {step === 1 && (
          <form onSubmit={handleStep1} className="flex flex-col gap-4 mb-5" noValidate>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="email" className="text-sm font-medium text-gray-700">Email</label>
              <input
                id="email"
                type="email"
                className={fieldCls(!!errors1.email)}
                value={email}
                onChange={handleEmailChange}
                placeholder="Ваш email"
                autoComplete="email"
                required
                maxLength={255}
              />
              <p className="text-xs text-red-500 min-h-[1rem]">{errors1.email}</p>
            </div>

            <div className="flex flex-col gap-1.5">
              <label htmlFor="password" className="text-sm font-medium text-gray-700">Пароль</label>
              <div className="relative">
                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  className={fieldCls(!!errors1.password) + ' pr-10'}
                  value={password}
                  onChange={handlePasswordChange}
                  placeholder="Ваш пароль"
                  autoComplete="new-password"
                  required
                  maxLength={60}
                />
                <button
                  type="button"
                  tabIndex={-1}
                  onClick={() => setShowPassword((v) => !v)}
                  className="absolute inset-y-0 right-0 flex items-center px-3 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  {showPassword ? <VisibilityOff fontSize="small" color="primary" sx={{'&:hover':{color:'primary.dark'}}} /> : <Visibility fontSize="small" color="primary" sx={{'&:hover':{color:'primary.dark'}}} />}
                </button>
              </div>
              <p className="text-xs text-red-500 min-h-[1rem]">{errors1.password}</p>
            </div>

            <div className="flex flex-col gap-1.5">
              <label htmlFor="confirm" className="text-sm font-medium text-gray-700">Підтвердіть пароль</label>
              <div className="relative">
                <input
                  id="confirm"
                  type={showConfirm ? 'text' : 'password'}
                  className={fieldCls(!!errors1.confirm) + ' pr-10'}
                  value={confirm}
                  onChange={handleConfirmChange}
                  placeholder="Підтвердіть пароль"
                  autoComplete="new-password"
                  required
                  maxLength={60}
                />
                <button
                  type="button"
                  tabIndex={-1}
                  onClick={() => setShowConfirm((v) => !v)}
                  className="absolute inset-y-0 right-0 flex items-center px-3 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  {showConfirm ? <VisibilityOff fontSize="small" color="primary" sx={{'&:hover':{color:'primary.dark'}}} /> : <Visibility fontSize="small" color="primary" sx={{'&:hover':{color:'primary.dark'}}} />}
                </button>
              </div>
              <p className="text-xs text-red-500 min-h-[1rem]">{errors1.confirm}</p>
            </div>

            <button
              type="submit"
              className="w-full inline-flex items-center justify-center py-2.5 bg-blue-700 text-white rounded-lg text-sm font-semibold transition hover:bg-blue-800 active:scale-[0.98] disabled:bg-blue-300 disabled:cursor-not-allowed"
              disabled={loading}
            >
              {loading ? 'Перевірка…' : 'Далі →'}
            </button>
          </form>
        )}

        {step === 2 && (
          <form onSubmit={handleStep2} className="flex flex-col gap-4 mb-5" noValidate>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="lastName" className="text-sm font-medium text-gray-700">Прізвище</label>
              <input
                id="lastName"
                type="text"
                className={fieldCls(!!errors2.lastName)}
                value={lastName}
                onChange={handleLastNameChange}
                placeholder="Ваше прізвище"
                required
                maxLength={50}
              />
              <p className="text-xs text-red-500 min-h-[1rem]">{errors2.lastName}</p>
            </div>

            <div className="flex flex-col gap-1.5">
              <label htmlFor="firstName" className="text-sm font-medium text-gray-700">Ім'я</label>
              <input
                id="firstName"
                type="text"
                className={fieldCls(!!errors2.firstName)}
                value={firstName}
                onChange={handleFirstNameChange}
                placeholder="Ваше ім'я"
                required
                maxLength={50}
              />
              <p className="text-xs text-red-500 min-h-[1rem]">{errors2.firstName}</p>
            </div>

            <div className="flex flex-col gap-1.5">
              <label htmlFor="patronymic" className="text-sm font-medium text-gray-700">
                По батькові <span className="text-xs font-normal text-gray-400">(необов'язково)</span>
              </label>
              <input
                id="patronymic"
                type="text"
                className={fieldCls(!!errors2.patronymic)}
                value={patronymic}
                onChange={handlePatronymicChange}
                placeholder="Ваше по батькові"
                maxLength={50}
              />
              <p className="text-xs text-red-500 min-h-[1rem]">{errors2.patronymic}</p>
            </div>

            <div className="flex flex-col gap-1.5">
              <label htmlFor="birthday" className="text-sm font-medium text-gray-700">
                Дата народження <span className="text-xs font-normal text-gray-400">(мін. вік 16)</span>
              </label>
              <input
                id="birthday"
                type="date"
                className={fieldCls(!!errors2.birthday)}
                value={birthday}
                onChange={handleBirthdayChange}
                required
                max={maxDate}
              />
              <p className="text-xs text-red-500 min-h-[1rem]">{errors2.birthday}</p>
            </div>

            <div className="flex gap-3">
              <button
                type="button"
                className="flex-1 inline-flex items-center justify-center py-2.5 bg-transparent text-blue-700 border-2 border-blue-700 rounded-lg text-sm font-semibold transition hover:bg-blue-50 disabled:opacity-50 disabled:cursor-not-allowed"
                onClick={() => setStep(1)}
                disabled={loading}
              >
                ← Назад
              </button>
              <button
                type="submit"
                className="flex-1 inline-flex items-center justify-center py-2.5 bg-blue-700 text-white rounded-lg text-sm font-semibold transition hover:bg-blue-800 active:scale-[0.98] disabled:bg-blue-300 disabled:cursor-not-allowed"
                disabled={loading}
              >
                {loading ? 'Реєстрація…' : 'Зареєструватися'}
              </button>
            </div>
          </form>
        )}

        <p className="text-center text-sm text-gray-500">
          Вже маєте акаунт?{' '}
          <Link to="/login" className="text-blue-700 font-medium hover:underline">Увійти</Link>
        </p>
      </div>
      </main>
    </div>
  );
}
