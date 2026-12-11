import AuthGate from '../../components/AuthGate';
import ClaimsPage from '../../components/pages/ClaimsPage';

export default function Claims() {
  return (
    <AuthGate>
      <ClaimsPage />
    </AuthGate>
  );
}
