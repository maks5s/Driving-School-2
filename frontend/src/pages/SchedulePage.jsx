import { useParams } from 'react-router-dom';
import Header from '../components/Header';
import ScheduleGrid from '../components/schedule/ScheduleGrid';

export default function SchedulePage() {
  const { entityType, entityId } = useParams();

  return (
    <div className="min-h-screen bg-slate-50">
      <Header />
      <div className="max-w-screen-xl mx-auto px-4 py-6">
        <div className="flex items-center justify-between mb-4 shrink-0">
          <h1 className="text-2xl font-bold text-slate-800">Розклад</h1>
        </div>
        <ScheduleGrid entityType={entityType} entityId={parseInt(entityId, 10)} />
      </div>
    </div>
  );
}
