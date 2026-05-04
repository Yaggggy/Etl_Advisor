import React, { useState, useEffect } from 'react';
import './styles/App.css';
import QueryForm from './components/QueryForm';
import ResultsDisplay from './components/ResultsDisplay';
import HealthStatus from './components/HealthStatus';
import LoadingSpinner from './components/LoadingSpinner';
import { queryTools, getHealth } from './services/api';

function App() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    // Check health on mount
    checkHealth();
  }, []);

  const checkHealth = async () => {
    try {
      const data = await getHealth();
      setStats(data);
    } catch (err) {
      console.error('Health check failed:', err);
    }
  };

  const handleQuery = async (requirements) => {
    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const response = await queryTools(requirements);
      
      if (response.status === 'success') {
        setResults(response);
      } else {
        setError(response.reasoning || 'Failed to get recommendations');
      }
    } catch (err) {
      setError(err.message || 'An error occurred');
      console.error('Query error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <h1>🔧 ETL Advisor</h1>
          <p>AI-Powered ETL Tool Recommendations</p>
        </div>
        <HealthStatus status={stats} />
      </header>

      <main className="app-main">
        <div className="container">
          {!results && (
            <section className="query-section">
              <QueryForm onSubmit={handleQuery} disabled={loading} />
            </section>
          )}

          {loading && <LoadingSpinner />}

          {error && (
            <div className="error-container">
              <div className="error-message">
                <h3>❌ Error</h3>
                <p>{error}</p>
                <button className="btn btn-secondary" onClick={() => setError(null)}>
                  Try Again
                </button>
              </div>
            </div>
          )}

          {results && !loading && (
            <section className="results-section">
              <div className="results-header">
                <h2>Top 3 Recommended ETL Tools</h2>
                <p className="confidence">
                  Confidence: {(results.overall_confidence * 100).toFixed(0)}% | 
                  Response Time: {results.execution_time_ms.toFixed(0)}ms
                </p>
              </div>
              <ResultsDisplay results={results} />
              <div className="action-buttons">
                <button 
                  className="btn btn-primary"
                  onClick={() => setResults(null)}
                >
                  New Query
                </button>
              </div>
            </section>
          )}
        </div>
      </main>

      <footer className="app-footer">
        <p>All recommendations based on official documentation analysis</p>
      </footer>
    </div>
  );
}

export default App;
