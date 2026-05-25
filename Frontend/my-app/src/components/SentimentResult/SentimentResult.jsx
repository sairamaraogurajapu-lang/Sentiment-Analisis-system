// src/components/SentimentResult/SentimentResult.jsx
import React from 'react';
import { useSentiment } from '../../context/SentimentContext';

const SentimentResult = () => {
  const { currentPrediction } = useSentiment();

  if (!currentPrediction) {
    return null;
  }

  const { sentiment, confidence } = currentPrediction;

  const getSentimentColor = () => {
    switch (sentiment) {
      case 'positive': return '#10b981';
      case 'negative': return '#ef4444';
      default: return '#6b7280';
    }
  };

  const getSentimentEmoji = () => {
    switch (sentiment) {
      case 'positive': return '😊';
      case 'negative': return '😞';
      default: return '😐';
    }
  };

  const containerStyle = {
    background: 'white',
    borderRadius: '12px',
    padding: '2rem',
    boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
    marginTop: '2rem'
  };

  const resultCardStyle = {
    borderLeft: `4px solid ${getSentimentColor()}`,
    padding: '1.5rem',
    background: '#f7fafc',
    borderRadius: '8px'
  };

  const badgeStyle = {
    display: 'inline-flex',
    alignItems: 'center',
    gap: '0.5rem',
    padding: '0.5rem 1rem',
    background: getSentimentColor(),
    color: 'white',
    borderRadius: '20px',
    fontWeight: '600',
    marginBottom: '1rem'
  };

  const confidenceBarContainerStyle = {
    background: '#e2e8f0',
    borderRadius: '10px',
    height: '10px',
    overflow: 'hidden',
    margin: '1rem 0'
  };

  const confidenceBarStyle = {
    width: `${confidence * 100}%`,
    height: '100%',
    background: getSentimentColor(),
    transition: 'width 0.5s ease'
  };

  return (
    <div style={containerStyle}>
      <h3 style={{ marginBottom: '1rem', color: '#2d3748' }}>Analysis Result</h3>
      <div style={resultCardStyle}>
        <div style={badgeStyle}>
          <span style={{ fontSize: '1.2rem' }}>{getSentimentEmoji()}</span>
          <span style={{ textTransform: 'capitalize' }}>{sentiment}</span>
        </div>

        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
            <span>Confidence Score</span>
            <span style={{ fontWeight: 'bold' }}>{(confidence * 100).toFixed(1)}%</span>
          </div>
          <div style={confidenceBarContainerStyle}>
            <div style={confidenceBarStyle}></div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SentimentResult;