import React from 'react';
import '../styles/components.css';

function LoadingSpinner() {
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

export default LoadingSpinner;
