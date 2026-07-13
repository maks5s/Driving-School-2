import { useState, useRef } from 'react';
import Header from '../components/Header';
import { uploadTests } from '../api/testing';
import UploadFileIcon from '@mui/icons-material/UploadFile';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import ErrorIcon from '@mui/icons-material/Error';

export default function TestUploadPage() {
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const acceptFile = (f) => {
    if (!f) return;
    setFile(f);
    setResult(null);
    setError(null);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    acceptFile(e.dataTransfer.files[0]);
  };

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    setResult(null);
    setError(null);
    try {
      const { data } = await uploadTests(file);
      setResult(data);
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === 'string' ? detail : JSON.stringify(detail, null, 2));
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setResult(null);
    setError(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <Header />

      <main className="flex-1 max-w-2xl mx-auto w-full py-12 px-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-1">Завантаження тестових питань</h1>
        <p className="text-gray-500 text-sm mb-8">
          Завантажте ZIP-архів, що містить <code className="bg-gray-100 px-1.5 py-0.5 rounded text-xs">tests.json</code>{' '}
          та зображення.
          Сервер перевірить файл та повідомить про будь-які помилки.
        </p>

        {/* Drop zone */}
        <div
          onDrop={handleDrop}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onClick={() => fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-colors ${
            dragging
              ? 'border-blue-400 bg-blue-50'
              : file
              ? 'border-blue-300 bg-blue-50/50'
              : 'border-gray-300 bg-white hover:border-blue-300 hover:bg-blue-50/30'
          }`}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".zip"
            className="hidden"
            onChange={(e) => acceptFile(e.target.files[0])}
          />
          {file ? (
            <div className="flex flex-col items-center gap-2">
              <UploadFileIcon sx={{ fontSize: 48, color: '#3b82f6' }} />
              <p className="font-semibold text-gray-900">{file.name}</p>
              <p className="text-sm text-gray-400">{(file.size / 1024).toFixed(1)} KB</p>
              <button
                onClick={(e) => { e.stopPropagation(); handleReset(); }}
                className="mt-2 text-xs text-gray-400 hover:text-red-500 underline transition-colors"
              >
                Видалити
              </button>
            </div>
          ) : (
            <div className="flex flex-col items-center gap-3">
              <UploadFileIcon sx={{ fontSize: 48, color: '#9ca3af' }} />
              <div>
                <p className="text-gray-700 font-medium">Перетягніть ZIP-файл сюди</p>
                <p className="text-gray-400 text-sm mt-1">або натисніть для вибору</p>
              </div>
              <span className="text-xs text-gray-400 bg-gray-100 px-3 py-1 rounded-full">
                лише .zip файли
              </span>
            </div>
          )}
        </div>

        {/* Upload button */}
        <button
          onClick={handleUpload}
          disabled={!file || loading}
          className="mt-4 w-full py-3.5 bg-blue-700 text-white rounded-xl font-semibold text-sm hover:bg-blue-800 active:scale-[0.99] transition-all disabled:opacity-50 shadow-sm"
        >
          {loading ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
              </svg>
              Завантаження…
            </span>
          ) : (
            'Завантажити'
          )}
        </button>

        {/* Success result */}
        {result && (
          <div className="mt-5 p-5 bg-green-50 border border-green-200 rounded-xl flex gap-3">
            <CheckCircleIcon sx={{ color: '#16a34a', flexShrink: 0, mt: 0.25 }} />
            <div>
              <p className="font-semibold text-green-800 mb-1">Завантажено успішно</p>
            </div>
          </div>
        )}

        {/* Error result */}
        {error && (
          <div className="mt-5 p-5 bg-red-50 border border-red-200 rounded-xl flex gap-3">
            <ErrorIcon sx={{ color: '#dc2626', flexShrink: 0, mt: 0.25 }} />
            <div>
              <p className="font-semibold text-red-800 mb-1">Помилка завантаження</p>
              <pre className="text-xs text-red-700 whitespace-pre-wrap break-all">{error}</pre>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
