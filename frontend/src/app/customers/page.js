import AuthGate from '../../components/AuthGate';
import CustomersPage from '../../components/pages/CustomersPage';

export default function Customers() {
  return (
    <AuthGate>
      <CustomersPage />
    </AuthGate>
  );
}
