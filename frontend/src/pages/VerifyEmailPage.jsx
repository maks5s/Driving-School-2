import { useEffect, useRef } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { verifyEmail } from '../api/auth';

export default function VerifyEmailPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const called = useRef(false);

  useEffect(() => {
    if (called.current) return;
    called.current = true;

    const token = searchParams.get('token');

    const run = async () => {
      if (!token) {
        toast.error('Токен верифікації не знайдено');
        navigate('/login');
        return;
      }
      try {
        await verifyEmail(token);
        toast.success('Email успішно підтверджено! Тепер можна увійти.');
      } catch {
        // error shown by interceptor
      } finally {
        navigate('/login');
      }
    };

    run();
  }, [searchParams, navigate]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-blue-100 p-6">
      <div className="bg-white rounded-2xl shadow-lg px-8 py-10 w-full max-w-sm text-center">
        <p className="text-xl font-bold text-blue-900">Підтвердження email…</p>
      </div>
    </div>
  );
}
