import React from 'react'
import './ConfidenceScore.css'

const ConfidenceScore = ({ confidence, color }) => {
  const percentage = (confidence * 100).toFixed(1)
  
  return (
    <div className="confidence-score">
      <div className="confidence-header">
        <span className="confidence-label">Confidence Score</span>
        <span className="confidence-value" style={{ color }}>
          {percentage}%
        </span>
      </div>
      <div className="confidence-bar-container">
        <div 
          className="confidence-bar"
          style={{ 
            width: `${percentage}%`,
            background: color
          }}
        />
      </div>
    </div>
  )
}

export default ConfidenceScore