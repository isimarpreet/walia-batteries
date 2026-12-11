import AuthGate from '../components/AuthGate';
import DashboardPage from '../components/pages/DashboardPage';

export default function Home() {
  return (
    <AuthGate>
      <DashboardPage />
    </AuthGate>
  );
}
