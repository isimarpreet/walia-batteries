import AuthGate from '../../components/AuthGate';
import BatteriesPage from '../../components/pages/BatteriesPage';

export default function Batteries() {
  return (
    <AuthGate>
      <BatteriesPage />
    </AuthGate>
  );
}
