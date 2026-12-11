import AuthGate from '../../../components/AuthGate';
import CreateClaimPage from '../../../components/pages/CreateClaimPage';

export default function CreateClaim() {
  return (
    <AuthGate>
      <CreateClaimPage />
    </AuthGate>
  );
}
