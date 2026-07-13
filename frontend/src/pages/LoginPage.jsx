import { useState } from 'react';
import { Link, useNavigate, Navigate } from 'react-router-dom';
import { login as loginApi } from '../api/auth';
import { useAuth } from '../contexts/AuthContext';
import Visibility from '@mui/icons-material/Visibility';
import VisibilityOff from '@mui/icons-material/VisibilityOff';
import Header from '../components/Header';
import { toast } from 'react-toastify';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function fieldCls(hasError) {
  return (
    'w-full px-3 py-2.5 border rounded-lg text-sm text-slate-800 bg-white outline-none transition ' +
    (hasError
      ? 'border-red-500 focus:border-red-500 focus:ring-2 focus:ring-red-500/10'
      : 'border-gray-300 focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10')
  );
}

function validateEmail(val) {
  if (!val) return 'Email обов\'язковий';
  if (val.length > 255) return 'Email не повинен перевищувати 255 символів';
  if (!EMAIL_RE.test(val)) return 'Невірний формат email';
  return '';
}

function validatePassword(val) {
  if (!val) return 'Пароль обов\'язковий';
  if (val.length < 4) return 'Пароль повинен містити не менше 4 символів';
  if (val.length > 60) return 'Пароль не повинен перевищувати 60 символів';
  return '';
}

export default function LoginPage() {
  const { login, user } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState({ email: '', password: '' });
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  if (user) return <Navigate to="/" replace />;

  const handleEmailChange = (e) => {
    const val = e.target.value.replace(/[\s/]/g, '');
    setEmail(val);
    setErrors((prev) => ({ ...prev, email: validateEmail(val) }));
  };

  const handlePasswordChange = (e) => {
    const val = e.target.value.replace(/[\s/]/g, '');
    setPassword(val);
    setErrors((prev) => ({ ...prev, password: validatePassword(val) }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const emailErr = validateEmail(email);
    const passErr = validatePassword(password);
    setErrors({ email: emailErr, password: passErr });
    if (emailErr || passErr) return;

    setLoading(true);
    try {
      const res = await loginApi({ email, password });
      login(res.data.access_token);
      navigate('/');
    } catch (error) {
      if (error.response?.status === 403) toast.info(error.response.data?.detail);
      if (error.response?.status === 401) setErrors({ email: error.response.data?.detail });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-1 flex items-center justify-center bg-gradient-to-br from-blue-50 to-blue-100 p-6">
      <div className="bg-white rounded-2xl shadow-lg px-8 py-10 w-full max-w-sm">
        <h1 className="text-2xl font-bold text-blue-900 mb-6 text-center">Увійти</h1>

        <form onSubmit={handleSubmit} className="flex flex-col gap-4 mb-5" noValidate>
          <div className="flex flex-col gap-1.5">
            <label htmlFor="email" className="text-sm font-medium text-gray-700">Email</label>
            <input
              id="email"
              type="email"
              className={fieldCls(!!errors.email)}
              value={email}
              onChange={handleEmailChange}
              placeholder="Ваш email"
              autoComplete="email"
              required
              maxLength={255}
            />
            <p className="text-xs text-red-500 min-h-[1rem]">{errors.email}</p>
          </div>

          <div className="flex flex-col gap-1.5">
            <label htmlFor="password" className="text-sm font-medium text-gray-700">Пароль</label>
            <div className="relative">
              <input
                id="password"
                type={showPassword ? 'text' : 'password'}
                className={fieldCls(!!errors.password) + ' pr-10'}
                value={password}
                onChange={handlePasswordChange}
                placeholder="Ваш пароль"
                autoComplete="current-password"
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
            <p className="text-xs text-red-500 min-h-[1rem]">{errors.password}</p>
          </div>

          <button
            type="submit"
            className="w-full inline-flex items-center justify-center py-2.5 bg-blue-700 text-white rounded-lg text-sm font-semibold transition hover:bg-blue-800 active:scale-[0.98] disabled:bg-blue-300 disabled:cursor-not-allowed"
            disabled={loading}
          >
            {loading ? 'Вхід…' : 'Увійти'}
          </button>
        </form>

        <p className="text-center text-sm text-gray-500">
          Немає акаунту?{' '}
          <Link to="/signup" className="text-blue-700 font-medium hover:underline">Зареєструватися</Link>
        </p>
      </div>
      </main>
    </div>
  );
}
