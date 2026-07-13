import Header from '../components/Header';

const features = [
  {
    icon: '🚗',
    title: 'Практичне навчання',
    desc: 'Заняття з досвідченими інструкторами на сучасних автомобілях з механічною та автоматичною коробками передач.',
  },
  {
    icon: '📚',
    title: 'Теоретичні заняття',
    desc: 'Структуровані групові заняття в зручних аудиторіях. Онлайн-тести для самостійної підготовки.',
  },
  {
    icon: '📅',
    title: 'Гнучкий розклад',
    desc: 'Оберіть зручний час для практики. Ваш розклад формується індивідуально відповідно до вашої зайнятості.',
  },
  {
    icon: '🏆',
    title: 'Висока успішність',
    desc: 'Понад 95% наших студентів складають іспит з водіння з першого разу.',
  },
];

const categories = [
  { name: 'Категорія B', desc: 'Легкові автомобілі — найпопулярніший курс' },
  { name: 'Механічна КП', desc: 'Повне освоєння водіння з механічною коробкою передач' },
  { name: 'Автоматична КП', desc: 'Навчання на автомобілях з автоматичною коробкою передач' },
];

export default function HomePage() {
  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1">
        {/* Hero */}
        <section className="bg-gradient-to-br from-blue-900 via-blue-800 to-blue-500 text-white py-20 px-6 flex items-center justify-center gap-16 flex-wrap">
          <div className="max-w-lg">
            <h1 className="text-4xl font-extrabold leading-tight mb-5">
              Ваш шлях до впевненого водіння
            </h1>
            <p className="text-lg text-blue-200 leading-relaxed mb-8">
              Автошкола — сучасна автошкола з індивідуальним підходом до кожного студента.
              Отримайте посвідчення швидко, безпечно та впевнено.
            </p>
            <div className="flex gap-4 flex-wrap">
              <a
                href="/signup"
                className="inline-flex items-center justify-center px-6 py-2.5 bg-white text-blue-800 rounded-lg text-sm font-semibold transition hover:bg-blue-50 active:scale-[0.98]"
              >
                Записатися
              </a>
              <a
                href="/login"
                className="inline-flex items-center justify-center px-6 py-2.5 bg-transparent text-white border-2 border-white rounded-lg text-sm font-semibold transition hover:bg-white/10"
              >
                Увійти
              </a>
            </div>
          </div>
          <div className="w-64 h-64 bg-white/10 rounded-full flex items-center justify-center backdrop-blur-sm">
            <span className="text-8xl mb-9">🚘</span>
          </div>
        </section>

        {/* Features */}
        <section className="max-w-6xl mx-auto px-6 py-16 w-full">
          <h2 className="text-2xl font-bold text-blue-900 mb-10 text-center">Чому обирають нас</h2>
          <div className="grid grid-cols-[repeat(auto-fit,minmax(220px,1fr))] gap-6">
            {features.map((f) => (
              <div
                key={f.title}
                className="bg-slate-100 rounded-xl p-8 shadow-sm hover:shadow-md hover:-translate-y-1 transition-all text-center"
              >
                <span className="text-4xl block mb-4">{f.icon}</span>
                <h3 className="text-base font-bold text-blue-900 mb-2">{f.title}</h3>
                <p className="text-sm text-slate-500 leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Categories */}
        <section className="bg-slate-100 py-16 px-6">
          <div className="max-w-6xl mx-auto">
            <h2 className="text-2xl font-bold text-blue-900 mb-10 text-center">Доступні категорії</h2>
            <div className="grid grid-cols-[repeat(auto-fit,minmax(240px,1fr))] gap-5">
              {categories.map((c) => (
                <div key={c.name} className="bg-white border-l-4 border-blue-700 rounded-lg p-6 shadow-sm">
                  <h3 className="text-base font-bold text-blue-900 mb-1.5">{c.name}</h3>
                  <p className="text-sm text-slate-500">{c.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* How it works */}
        <section className="max-w-6xl mx-auto px-6 py-16 flex gap-16 items-start flex-wrap">
          <div className="flex-[2] min-w-[260px]">
            <h2 className="text-2xl font-bold text-blue-900 mb-5">Як це працює</h2>
            <ol className="pl-6 flex flex-col gap-3 list-decimal">
              <li className="text-sm text-slate-600 leading-relaxed">Зареєструйтесь та підтвердіть свою електронну адресу</li>
              <li className="text-sm text-slate-600 leading-relaxed">Подайте заявку на вступ до навчальної групи</li>
              <li className="text-sm text-slate-600 leading-relaxed">Відвідуйте теоретичні заняття за розкладом вашої групи</li>
              <li className="text-sm text-slate-600 leading-relaxed">Проходьте індивідуальні практичні заняття з інструктором</li>
              <li className="text-sm text-slate-600 leading-relaxed">Складіть іспит та отримайте посвідчення водія</li>
            </ol>
          </div>

          <div className="flex-1 min-w-[200px] flex flex-col gap-6">
            {[
              { number: '500+', label: 'Випускників' },
              { number: '15+', label: 'Інструкторів' },
              { number: '95%', label: 'Успішність' },
            ].map(({ number, label }) => (
              <div key={label} className="text-center">
                <span className="block text-4xl font-extrabold text-blue-700">{number}</span>
                <span className="text-sm text-slate-500">{label}</span>
              </div>
            ))}
          </div>
        </section>
      </main>

      <footer className="bg-slate-800 text-slate-400 text-center py-5 text-sm">
        <p>© 2025 Автошкола. Всі права захищено.</p>
      </footer>
    </div>
  );
}
