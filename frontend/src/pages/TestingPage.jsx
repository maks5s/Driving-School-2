import { useState, useEffect, useRef, useCallback } from 'react';
import Header from '../components/Header';
import {
  startTesting,
  getStats,
  getThemeQuestions,
  getThemeUnanswered,
  getThemeIncorrect,
  submitAnswer,
} from '../api/testing';

const TOTAL_TIME = 20 * 60;
const PASS_THRESHOLD = 18;

const CIRCLE_STYLES = {
  correct: 'bg-green-500 text-white',
  wrong: 'bg-red-500 text-white',
  current: 'bg-blue-600 text-white ring-2 ring-blue-300 ring-offset-1',
  unanswered: 'bg-gray-200 text-gray-600 hover:bg-gray-300',
  'correct-viewed': 'bg-green-500 text-white ring-2 ring-green-300 ring-offset-1',
  'wrong-viewed': 'bg-red-500 text-white ring-2 ring-red-300 ring-offset-1',
  'unanswered-viewed': 'bg-gray-300 text-gray-700 ring-2 ring-gray-400 ring-offset-1',
};

const MODE_LABELS = {
  exam: 'Іспит ПДР',
  theme: 'Всі питання теми',
  unanswered: 'Непройдені питання',
  incorrect: 'Помилкові відповіді',
};

export default function TestingPage() {
  const [phase, setPhase] = useState('dashboard');
  const [mode, setMode] = useState(null);
  const [currentTheme, setCurrentTheme] = useState(null);
  const [stats, setStats] = useState([]);
  const [statsLoading, setStatsLoading] = useState(true);
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selected, setSelected] = useState({});
  const [revealed, setRevealed] = useState({});
  const [timeLeft, setTimeLeft] = useState(TOTAL_TIME);
  const [loading, setLoading] = useState(false);
  const [resultsOpen, setResultsOpen] = useState(false);

  const timerRef = useRef(null);
  const isExam = mode === 'exam';

  const loadStats = useCallback(async () => {
    setStatsLoading(true);
    try {
      const { data } = await getStats();
      setStats(data);
    } catch {
      // handled by interceptor
    } finally {
      setStatsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (phase === 'dashboard') loadStats();
  }, [phase, loadStats]);

  const stopTimer = useCallback(() => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  }, []);

  useEffect(() => () => stopTimer(), [stopTimer]);

  useEffect(() => {
    if (phase === 'active' && isExam && timeLeft === 0) {
      stopTimer();
      setResultsOpen(true);
    }
  }, [phase, isExam, timeLeft, stopTimer]);

  const startSession = async (fetchFn, modeKey, theme = null) => {
    setLoading(true);
    try {
      const { data } = await fetchFn();
      setQuestions(data);
      setCurrentIndex(0);
      setSelected({});
      setRevealed({});
      setMode(modeKey);
      setCurrentTheme(theme);
      setTimeLeft(TOTAL_TIME);
      setPhase('active');
      if (modeKey === 'exam') {
        timerRef.current = setInterval(() => {
          setTimeLeft((t) => (t > 0 ? t - 1 : 0));
        }, 1000);
      }
    } catch {
      // handled by toast
    } finally {
      setLoading(false);
    }
  };

  const handleSelectOption = (optionId) => {
    if (revealed[currentIndex] !== undefined) return;
    setSelected((prev) => ({ ...prev, [currentIndex]: optionId }));
  };

  const handleAnswer = () => {
    const optionId = selected[currentIndex];
    if (optionId === undefined) return;

    const q = questions[currentIndex];
    const isCorrect = q.answer_id === optionId;
    const nextRevealed = { ...revealed, [currentIndex]: optionId };
    setRevealed(nextRevealed);

    // if (!isExam) {
    //   submitAnswer(q.id, isCorrect).catch(() => {});
    // }
    submitAnswer(q.id, isCorrect).catch(() => {});

    const allDone = Object.keys(nextRevealed).length === questions.length;
    if (allDone) {
      setTimeout(() => {
        stopTimer();
        setResultsOpen(true);
      }, 800);
      return;
    }

    setTimeout(() => {
      setCurrentIndex((ci) => {
        for (let i = 1; i <= questions.length; i++) {
          const next = (ci + i) % questions.length;
          if (nextRevealed[next] === undefined) return next;
        }
        return ci;
      });
    }, 800);
  };

  const handleSkip = () => {
    for (let i = 1; i <= questions.length; i++) {
      const next = (currentIndex + i) % questions.length;
      if (revealed[next] === undefined) {
        setCurrentIndex(next);
        return;
      }
    }
  };

  const handleFinish = () => {
    stopTimer();
    setResultsOpen(true);
  };

  const handleReviewAnswers = () => {
    setResultsOpen(false);
    setCurrentIndex(0);
    setPhase('review');
  };

  const handleBackToDashboard = () => {
    stopTimer();
    setResultsOpen(false);
    setPhase('dashboard');
    setQuestions([]);
    setSelected({});
    setRevealed({});
    setTimeLeft(TOTAL_TIME);
    setMode(null);
    setCurrentTheme(null);
  };

  const handleNewExam = () => {
    stopTimer();
    setResultsOpen(false);
    startSession(startTesting, 'exam');
  };

  const correctCount = Object.entries(revealed).filter(
    ([idx, optId]) => questions[+idx]?.answer_id === optId
  ).length;
  const passed = correctCount >= PASS_THRESHOLD;

  const getStatus = (i) => {
    if (revealed[i] !== undefined) {
      return questions[i]?.answer_id === revealed[i] ? 'correct' : 'wrong';
    }
    return i === currentIndex ? 'current' : 'unanswered';
  };

  const getReviewStatus = (i) => {
    let base;
    if (revealed[i] !== undefined) {
      base = questions[i]?.answer_id === revealed[i] ? 'correct' : 'wrong';
    } else {
      base = 'unanswered';
    }
    return i === currentIndex ? `${base}-viewed` : base;
  };

  const formatTime = (s) =>
    `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;

  const q = questions[currentIndex];
  const selId = selected[currentIndex];
  const revId = revealed[currentIndex];
  const isRevealed = revId !== undefined;
  const showAsRevealed = isRevealed || phase === 'review';

  const optionStyle = (optId) => {
    const base =
      'w-full text-left px-5 py-3.5 rounded-xl border-2 text-sm font-medium transition-all duration-200';
    if (showAsRevealed) {
      if (optId === q?.answer_id) return `${base} border-green-500 bg-green-50 text-green-800`;
      if (optId === revId) return `${base} border-red-400 bg-red-50 text-red-700`;
      return `${base} border-gray-100 bg-gray-50 text-gray-400`;
    }
    if (selId === optId) return `${base} border-blue-500 bg-blue-50 text-blue-900 cursor-pointer`;
    return `${base} border-gray-200 bg-white hover:bg-gray-50 text-gray-800 cursor-pointer`;
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <Header />

      <main className="flex-1">
        {/* ── Dashboard ── */}
        {phase === 'dashboard' && (
          <div className="max-w-4xl mx-auto py-8 px-6">
            {/* Exam card */}
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8 mb-8">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <h1 className="text-2xl font-bold text-gray-900 mb-1">Іспит ПДР</h1>
                  <p className="text-gray-500 text-sm">
                    20 випадкових питань · 20 хвилин · {PASS_THRESHOLD}+ правильних відповідей
                  </p>
                </div>
                <button
                  onClick={() => startSession(startTesting, 'exam')}
                  disabled={loading}
                  className="px-8 py-3 bg-blue-700 text-white text-base font-semibold rounded-xl hover:bg-blue-800 active:scale-[0.98] transition-all disabled:opacity-60 shadow-md shadow-blue-700/20 shrink-0"
                >
                  {loading ? 'Завантаження…' : 'Розпочати іспит'}
                </button>
              </div>
            </div>

            {/* Themes list */}
            <h2 className="text-lg font-semibold text-gray-800 mb-4">Теми</h2>
            {statsLoading ? (
              <div className="text-center py-12 text-gray-400">Завантаження статистики…</div>
            ) : stats.length === 0 ? (
              <div className="text-center py-12 text-gray-400">Питання ще не завантажені</div>
            ) : (
              <div className="space-y-3">
                {stats.map((theme) => {
                  const progressPct =
                    theme.total > 0 ? (theme.answered / theme.total) * 100 : 0;
                  return (
                    <div
                      key={theme.theme_id}
                      className="bg-white rounded-2xl border border-gray-100 overflow-hidden shadow-sm"
                    >
                      {/* Stats */}
                      <div className="p-5">
                        <p className="font-semibold text-gray-900 mb-3">{theme.theme_name}</p>
                        <div className="w-full bg-gray-100 rounded-full h-1.5 mb-2">
                          <div
                            className="bg-blue-500 h-1.5 rounded-full transition-all"
                            style={{ width: `${progressPct}%` }}
                          />
                        </div>
                        <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-gray-500">
                          <span>
                            Всього:{' '}
                            <span className="font-medium text-gray-700">{theme.total}</span>
                          </span>
                          <span>
                            Пройдено:{' '}
                            <span className="font-medium text-gray-600">{theme.answered}</span>
                          </span>
                          <span>
                            Не пройдено:{' '}
                            <span className="font-medium text-gray-600">{theme.unanswered}</span>
                          </span>
                          <span>
                            Помилково:{' '}
                            <span className="font-medium text-red-500">{theme.incorrect}</span>
                          </span>
                          <span>
                            Правильно:{' '}
                            <span className="font-medium text-green-600">{theme.answered - theme.incorrect}</span>
                          </span>
                        </div>
                      </div>

                      {/* Action buttons */}
                      <div className="border-t border-gray-100 bg-white px-5 py-3 flex flex-wrap gap-2">
                        <button
                          onClick={() =>
                            startSession(
                              () => getThemeQuestions(theme.theme_id),
                              'theme',
                              { id: theme.theme_id, name: theme.theme_name }
                            )
                          }
                          disabled={loading}
                          className="flex items-center gap-1.5 px-4 py-2 text-sm font-semibold bg-gray-700 text-white rounded-lg hover:bg-gray-800 disabled:opacity-50 transition-colors"
                        >
                          <svg className="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                          </svg>
                          Всі питання
                          <span className="text-gray-400 font-normal">({theme.total})</span>
                        </button>
                        <button
                          onClick={() =>
                            startSession(
                              () => getThemeUnanswered(theme.theme_id),
                              'unanswered',
                              { id: theme.theme_id, name: theme.theme_name }
                            )
                          }
                          disabled={loading || theme.unanswered === 0}
                          className="flex items-center gap-1.5 px-4 py-2 text-sm font-semibold bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                        >
                          <svg className="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                          </svg>
                          Непройдені
                          <span className="text-blue-200 font-normal">({theme.unanswered})</span>
                        </button>
                        <button
                          onClick={() =>
                            startSession(
                              () => getThemeIncorrect(theme.theme_id),
                              'incorrect',
                              { id: theme.theme_id, name: theme.theme_name }
                            )
                          }
                          disabled={loading || theme.incorrect === 0}
                          className="flex items-center gap-1.5 px-4 py-2 text-sm font-semibold bg-red-500 text-white rounded-lg hover:bg-red-600 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                        >
                          <svg className="w-3.5 h-3.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                          </svg>
                          Помилкові відповіді
                          <span className="text-red-200 font-normal">({theme.incorrect})</span>
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}

        {/* ── Active test ── */}
        {phase === 'active' && q && (
          <div className="max-w-4xl mx-auto py-8 px-6">
            <div className="flex items-center justify-between mb-6">
              <div>
                <p className="text-sm font-medium text-gray-700">{MODE_LABELS[mode]}</p>
                {currentTheme && (
                  <p className="text-xs text-gray-400 mt-0.5">{currentTheme.name}</p>
                )}
              </div>
              {isExam ? (
                <div
                  className={`text-xl font-mono font-semibold px-6 py-2.5 rounded-xl border-2 transition-colors ${
                    timeLeft < 60
                      ? 'border-red-400 text-red-600 bg-red-50'
                      : timeLeft < 300
                      ? 'border-yellow-400 text-yellow-700 bg-yellow-50'
                      : 'border-gray-200 text-gray-800 bg-white'
                  }`}
                >
                  {formatTime(timeLeft)}
                </div>
              ) : (
                <span className="text-sm text-gray-500">
                  {Object.keys(revealed).length} / {questions.length}
                </span>
              )}
            </div>

            <div className="flex justify-center gap-2 mb-8 flex-wrap">
              {questions.map((_, i) => (
                <button
                  key={i}
                  onClick={() => setCurrentIndex(i)}
                  className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold transition-all ${CIRCLE_STYLES[getStatus(i)]}`}
                >
                  {i + 1}
                </button>
              ))}
            </div>

            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
              <p className="text-base font-medium text-gray-900 leading-relaxed mb-6">
                {q.question}
              </p>

              {q.image_url && (
                <div className="mb-6 flex justify-center">
                  <img
                    src={q.image_url}
                    alt="Ілюстрація до питання"
                    className="max-h-64 max-w-full rounded-xl object-contain border border-gray-100"
                  />
                </div>
              )}

              <div className="space-y-3 mb-8">
                {q.options.map((opt) => (
                  <button
                    key={opt.id}
                    onClick={() => handleSelectOption(opt.id)}
                    disabled={isRevealed}
                    className={optionStyle(opt.id)}
                  >
                    {opt.text}
                  </button>
                ))}
              </div>

              <div className="flex justify-between items-center">
                <button
                  onClick={handleSkip}
                  className="px-7 py-2.5 border-2 border-gray-300 rounded-full text-gray-600 text-sm font-medium hover:bg-gray-50 transition-colors"
                >
                  Пропустити
                </button>
                <button
                  onClick={handleFinish}
                  className="px-8 py-2.5 border-2 border-red-300 text-red-500 bg-red-50 rounded-full text-sm font-medium hover:border-red-400 hover:bg-red-100 transition-colors"
                >
                  Завершити
                </button>
                <button
                  onClick={handleAnswer}
                  disabled={selId === undefined || isRevealed}
                  className="px-7 py-2.5 bg-blue-700 text-white rounded-full text-sm font-medium hover:bg-blue-800 disabled:opacity-40 transition-colors"
                >
                  Відповісти
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ── Review ── */}
        {phase === 'review' && q && (
          <div className="max-w-4xl mx-auto py-8 px-6">
            {isExam ? (
              <div
                className={`flex flex-wrap items-center justify-between gap-4 px-6 py-4 rounded-2xl mb-6 ${
                  passed
                    ? 'bg-green-50 border border-green-200'
                    : 'bg-red-50 border border-red-200'
                }`}
              >
                <div className="flex items-center gap-3">
                  {passed ? (
                    <svg
                      className="w-7 h-7 text-green-600 shrink-0"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                      strokeWidth={2.5}
                    >
                      <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                    </svg>
                  ) : (
                    <svg
                      className="w-7 h-7 text-red-500 shrink-0"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                      strokeWidth={2.5}
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M6 18L18 6M6 6l12 12"
                      />
                    </svg>
                  )}
                  <div>
                    <p
                      className={`font-bold text-lg leading-tight ${
                        passed ? 'text-green-800' : 'text-red-800'
                      }`}
                    >
                      {passed ? 'Тест пройдено' : 'Тест не пройдено'}
                    </p>
                    <p className={`text-sm ${passed ? 'text-green-600' : 'text-red-500'}`}>
                      {correctCount} / {questions.length} правильних · потрібно {PASS_THRESHOLD}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <button
                    onClick={handleNewExam}
                    className="px-5 py-2 bg-blue-700 text-white text-sm font-semibold rounded-xl hover:bg-blue-800 transition-colors"
                  >
                    Новий іспит
                  </button>
                  <button
                    onClick={handleBackToDashboard}
                    className="px-5 py-2 border border-gray-300 text-gray-600 text-sm font-semibold rounded-xl hover:bg-gray-50 transition-colors"
                  >
                    До тем
                  </button>
                </div>
              </div>
            ) : (
              <div className="flex flex-wrap items-center justify-between gap-4 px-6 py-4 rounded-2xl mb-6 bg-blue-50 border border-blue-200">
                <div>
                  <p className="font-bold text-lg text-blue-800">{currentTheme?.name}</p>
                  <p className="text-sm text-blue-600">
                    {correctCount} / {questions.length} правильних відповідей
                  </p>
                </div>
                <button
                  onClick={handleBackToDashboard}
                  className="px-5 py-2 bg-blue-700 text-white text-sm font-semibold rounded-xl hover:bg-blue-800 transition-colors"
                >
                  До тем
                </button>
              </div>
            )}

            <div className="flex justify-center gap-2 mb-8 flex-wrap">
              {questions.map((_, i) => (
                <button
                  key={i}
                  onClick={() => setCurrentIndex(i)}
                  className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold transition-all ${CIRCLE_STYLES[getReviewStatus(i)]}`}
                >
                  {i + 1}
                </button>
              ))}
            </div>

            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
              {revId === undefined && (
                <span className="inline-flex items-center mb-4 px-3 py-1 bg-gray-100 rounded-full text-xs text-gray-500 font-medium">
                  Без відповіді
                </span>
              )}

              <p className="text-base font-medium text-gray-900 leading-relaxed mb-6">
                {q.question}
              </p>

              {q.image_url && (
                <div className="mb-6 flex justify-center">
                  <img
                    src={q.image_url}
                    alt="Ілюстрація до питання"
                    className="max-h-64 max-w-full rounded-xl object-contain border border-gray-100"
                  />
                </div>
              )}

              <div className="space-y-3">
                {q.options.map((opt) => (
                  <div key={opt.id} className={optionStyle(opt.id)}>
                    {opt.text}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Results modal */}
      {resultsOpen && (
        <div
          className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50"
          onClick={(e) => e.target === e.currentTarget && handleReviewAnswers()}
        >
          <div className="bg-white rounded-3xl shadow-2xl p-10 max-w-sm w-full text-center">
            {isExam ? (
              <>
                {passed ? (
                  <>
                    <div className="w-20 h-20 rounded-full bg-green-100 flex items-center justify-center mx-auto mb-5">
                      <svg
                        className="w-10 h-10 text-green-600"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth={2.5}
                      >
                        <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                      </svg>
                    </div>
                    <h2 className="text-2xl font-bold text-green-700 mb-2">Тест пройдено!</h2>
                  </>
                ) : (
                  <>
                    <div className="w-20 h-20 rounded-full bg-red-100 flex items-center justify-center mx-auto mb-5">
                      <svg
                        className="w-10 h-10 text-red-600"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth={2.5}
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          d="M6 18L18 6M6 6l12 12"
                        />
                      </svg>
                    </div>
                    <h2 className="text-2xl font-bold text-red-700 mb-2">Тест не пройдено</h2>
                  </>
                )}
                <p className="text-gray-600 mb-1">
                  Правильних відповідей:{' '}
                  <span className="font-bold text-gray-900">{correctCount}</span> / {questions.length}
                </p>
                <p className="text-gray-400 text-sm mb-8">
                  Прохідний бал: {PASS_THRESHOLD} правильних відповідей
                </p>
                <div className="flex flex-col gap-3">
                  <button
                    onClick={handleReviewAnswers}
                    className="w-full py-3 bg-blue-700 text-white rounded-xl font-semibold hover:bg-blue-800 transition-colors"
                  >
                    Переглянути відповіді
                  </button>
                  <button
                    onClick={handleNewExam}
                    className="w-full py-3 border-2 border-gray-200 text-gray-600 rounded-xl font-medium hover:bg-gray-50 transition-colors"
                  >
                    Новий іспит
                  </button>
                </div>
              </>
            ) : (
              <>
                <div className="w-20 h-20 rounded-full bg-blue-100 flex items-center justify-center mx-auto mb-5">
                  <svg
                    className="w-10 h-10 text-blue-600"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth={2.5}
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                    />
                  </svg>
                </div>
                <h2 className="text-2xl font-bold text-blue-700 mb-2">Завершено!</h2>
                <p className="text-gray-500 text-sm mb-1">{currentTheme?.name}</p>
                <p className="text-gray-600 mb-1">
                  Правильних відповідей:{' '}
                  <span className="font-bold text-gray-900">{correctCount}</span> / {questions.length}
                </p>
                <p className="text-gray-400 text-sm mb-8">
                  Помилкових: {questions.length - correctCount}
                </p>
                <div className="flex flex-col gap-3">
                  <button
                    onClick={handleReviewAnswers}
                    className="w-full py-3 bg-blue-700 text-white rounded-xl font-semibold hover:bg-blue-800 transition-colors"
                  >
                    Переглянути відповіді
                  </button>
                  <button
                    onClick={handleBackToDashboard}
                    className="w-full py-3 border-2 border-gray-200 text-gray-600 rounded-xl font-medium hover:bg-gray-50 transition-colors"
                  >
                    До тем
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
