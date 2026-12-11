import AuthGate from '../../components/AuthGate';
import BrandsPage from '../../components/pages/BrandsPage';

export default function Brands() {
  return (
    <AuthGate>
      <BrandsPage />
    </AuthGate>
  );
}
