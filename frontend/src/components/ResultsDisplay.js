import React, { useState } from 'react';
import '../styles/components.css';

function ResultsDisplay({ results }) {
  const [expandedTool, setExpandedTool] = useState(0);

  const getMedalEmoji = (rank) => {
    switch(rank) {
      case 1: return '🥇';
      case 2: return '🥈';
      case 3: return '🥉';
      default: return '#' + rank;
    }
  };

  const getScoreColor = (score) => {
    if (score >= 0.85) return '#10b981'; // green
    if (score >= 0.7) return '#f59e0b'; // amber
    return '#ef4444'; // red
  };

  return (
    <div className="results-container">
      <div className="reasoning-box">
        <h3>💡 Analysis</h3>
        <p>{results.reasoning}</p>
      </div>

      <div className="tools-grid">
        {results.top_3_tools.map((tool, index) => (
          <div 
            key={index} 
            className="tool-card"
            onClick={() => setExpandedTool(expandedTool === index ? -1 : index)}
          >
            <div className="tool-header">
              <div className="tool-rank">
                <span className="medal">{getMedalEmoji(tool.rank)}</span>
                <span className="rank-number">#{tool.rank}</span>
              </div>
              <h3>{tool.tool_name}</h3>
              <div className="score-badge" style={{ backgroundColor: getScoreColor(tool.match_score) }}>
                {(tool.match_score * 100).toFixed(0)}% Match
              </div>
            </div>

            {expandedTool === index && (
              <div className="tool-details">
                <h4>Key Characteristics:</h4>
                <div className="features-list">
                  {Object.entries(tool.comparison_data).map(([feature, data]) => (
                    <div key={feature} className="feature-item">
                      <div className="feature-header">
                        <strong>{feature}</strong>
                        <span className="confidence">
                          {(data.confidence_score * 100).toFixed(0)}%
                        </span>
                      </div>
                      <p className="feature-value">{data.value}</p>
                      <a 
                        href={data.source_url} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="source-link"
                      >
                        📖 View Source
                      </a>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="tool-footer">
              <span>{expandedTool === index ? '▼' : '▶'} Click to expand</span>
            </div>
          </div>
        ))}
      </div>

      <div className="comparison-table">
        <h3>Detailed Comparison</h3>
        <div className="table-responsive">
          <table>
            <thead>
              <tr>
                <th>Feature</th>
                {results.top_3_tools.map((tool, idx) => (
                  <th key={idx}>{tool.tool_name}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {/* Get all unique features */}
              {getAllFeatures(results.top_3_tools).map((feature) => (
                <tr key={feature}>
                  <td className="feature-name"><strong>{feature}</strong></td>
                  {results.top_3_tools.map((tool, idx) => {
                    const data = tool.comparison_data[feature];
                    return (
                      <td key={idx} className="feature-cell">
                        {data ? (
                          <>
                            <p>{data.value}</p>
                            <a 
                              href={data.source_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="small-link"
                            >
                              Source
                            </a>
                          </>
                        ) : (
                          <span className="na">N/A</span>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function getAllFeatures(tools) {
  const features = new Set();
  tools.forEach(tool => {
    Object.keys(tool.comparison_data).forEach(feature => features.add(feature));
  });
  return Array.from(features).sort();
}

export default ResultsDisplay;
