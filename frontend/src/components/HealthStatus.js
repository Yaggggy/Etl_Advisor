import React from 'react';
import '../styles/components.css';

export function HealthStatus({ status }) {
  if (!status) return null;

  return (
    <div className="health-status">
      <div className={`status-indicator ${status.database_connected ? 'healthy' : 'unhealthy'}`}>
        <span>DB</span>
      </div>
      <div className={`status-indicator ${status.vector_store_ready ? 'healthy' : 'unhealthy'}`}>
        <span>Vector</span>
      </div>
      <span className="status-text">
        {status.status === 'healthy' ? '✓ All Systems' : '⚠ Degraded'}
      </span>
    </div>
  );
}

export function LoadingSpinner() {
  return (
    <div className="loading-container">
      <div className="spinner">
        <div></div>
        <div></div>
        <div></div>
        <div></div>
      </div>
      <h2>Analyzing your requirements...</h2>
      <p>Searching documentation and generating recommendations</p>
    </div>
  );
}

export default HealthStatus;
