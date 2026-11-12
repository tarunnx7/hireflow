import { useEffect, useState } from 'react';
import { checkApiHealth } from '../../../services/healthServices';

export default function DashboardPage() {
  const [apiStatus, setApiStatus] = useState('Checking...');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchApiHealth = async () => {
      try {
        const response = await checkApiHealth();
        setApiStatus(response.status);
      } catch {
        setError('Unable to connect to the backend.');
      }
    };

    void fetchApiHealth();
  }, []);

  return (
    <div>
      <h1>HireFlow Dashboard</h1>
      <p>Welcome to HireFlow.</p>

      <section>
        <h2>Backend Connection</h2>
        {error ? (
          <p>{error}</p>
        ) : (
          <p>API Status: {apiStatus}</p>
        )}
      </section>
    </div>
  );
}