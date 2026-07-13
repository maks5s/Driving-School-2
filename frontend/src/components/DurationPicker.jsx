const SEL =
  'px-3 py-2 border border-gray-300 rounded-lg text-sm outline-none focus:border-blue-700 focus:ring-2 focus:ring-blue-700/10 bg-white w-full';

export default function DurationPicker({ value, onChange }) {
  const [rawH, rawM] = (value || '02:00').split(':');
  const hours = parseInt(rawH, 10) || 0;
  const minutes = parseInt(rawM, 10) || 0;

  const pad = (n) => String(n).padStart(2, '0');

  const handleHours = (e) => {
    const h = Number(e.target.value);
    let m = minutes;
    if (h === 0 && m < 30) m = 30;
    if (h === 8 && m > 0) m = 0;
    onChange(`${pad(h)}:${pad(m)}`);
  };

  const handleMinutes = (e) => {
    onChange(`${pad(hours)}:${pad(Number(e.target.value))}`);
  };

  const validMinutes = [0, 15, 30, 45].filter((m) => {
    if (hours === 0) return m >= 30;
    if (hours === 8) return m === 0;
    return true;
  });

  return (
    <div className="flex gap-2">
      <select className={SEL} value={hours} onChange={handleHours}>
        {Array.from({ length: 9 }, (_, i) => (
          <option key={i} value={i}>{pad(i)} год</option>
        ))}
      </select>
      <select className={SEL} value={minutes} onChange={handleMinutes}>
        {validMinutes.map((m) => (
          <option key={m} value={m}>{pad(m)} хв</option>
        ))}
      </select>
    </div>
  );
}
