import React, { useState } from 'react';
import '../styles/components.css';

function QueryForm({ onSubmit, disabled }) {
  const [formData, setFormData] = useState({
    use_case: 'batch',
    scale: 'mid-size',
    budget: 'medium',
    cloud_preference: 'hybrid',
    realtime_needed: false,
    ease_vs_flexibility: 'balanced',
    additional_requirements: ''
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData({
      ...formData,
      [name]: type === 'checkbox' ? checked : value
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <div className="form-container">
      <form onSubmit={handleSubmit} className="query-form">
        <h2>Describe Your Requirements</h2>

        <div className="form-section">
          <label>
            <span>Use Case</span>
            <select 
              name="use_case" 
              value={formData.use_case}
              onChange={handleChange}
              required
            >
              <option value="batch">Batch Processing</option>
              <option value="streaming">Real-time Streaming</option>
              <option value="hybrid">Hybrid (Both)</option>
            </select>
          </label>
        </div>

        <div className="form-row">
          <label>
            <span>Scale</span>
            <select 
              name="scale" 
              value={formData.scale}
              onChange={handleChange}
              required
            >
              <option value="startup">Startup</option>
              <option value="mid-size">Mid-Size</option>
              <option value="enterprise">Enterprise</option>
            </select>
          </label>

          <label>
            <span>Budget</span>
            <select 
              name="budget" 
              value={formData.budget}
              onChange={handleChange}
              required
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </label>
        </div>

        <div className="form-row">
          <label>
            <span>Cloud Preference</span>
            <select 
              name="cloud_preference" 
              value={formData.cloud_preference}
              onChange={handleChange}
              required
            >
              <option value="cloud">Cloud-Only</option>
              <option value="on-premise">On-Premise</option>
              <option value="hybrid">Hybrid</option>
            </select>
          </label>

          <label>
            <span>Ease vs Flexibility</span>
            <select 
              name="ease_vs_flexibility" 
              value={formData.ease_vs_flexibility}
              onChange={handleChange}
              required
            >
              <option value="ease">Easy to Use</option>
              <option value="balanced">Balanced</option>
              <option value="flexibility">Maximum Flexibility</option>
            </select>
          </label>
        </div>

        <div className="form-section">
          <label className="checkbox-label">
            <input 
              type="checkbox" 
              name="realtime_needed" 
              checked={formData.realtime_needed}
              onChange={handleChange}
            />
            <span>Real-time processing needed</span>
          </label>
        </div>

        <div className="form-section">
          <label>
            <span>Additional Requirements (Optional)</span>
            <textarea 
              name="additional_requirements" 
              value={formData.additional_requirements}
              onChange={handleChange}
              placeholder="e.g., Must support Kafka, need Python support, require strong community..."
              rows="4"
            />
          </label>
        </div>

        <button 
          type="submit" 
          className="btn btn-primary btn-large"
          disabled={disabled}
        >
          {disabled ? 'Analyzing...' : 'Get Recommendations'}
        </button>
      </form>
    </div>
  );
}

export default QueryForm;
