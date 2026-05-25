// src/components/SentimentForm/SentimentForm.jsx
import React, { useState } from 'react';
import { useSentiment } from '../../context/SentimentContext';
import Loader from '../Loader/Loader';

const SentimentForm = () => {
  const [text, setText] = useState('');
  const { predictSentiment, loading } = useSentiment();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!text.trim()) return;
    await predictSentiment(text);
  };

  const formStyle = {
    background: 'white',
    borderRadius: '12px',
    padding: '2rem',
    boxShadow: '0 4px 20px rgba(0,0,0,0.08)'
  };

  const labelStyle = {
    display: 'block',
    fontWeight: '600',
    marginBottom: '0.5rem',
    color: '#2d3748'
  };

  const textareaStyle = {
    width: '100%',
    padding: '1rem',
    border: '2px solid #e2e8f0',
    borderRadius: '8px',
    fontSize: '1rem',
    fontFamily: 'inherit',
    resize: 'vertical',
    outline: 'none'
  };

  const buttonStyle = {
    marginTop: '1rem',
    padding: '0.75rem 1.5rem',
    background: loading || !text.trim() ? '#cbd5e0' : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    border: 'none',
    borderRadius: '8px',
    fontSize: '1rem',
    fontWeight: '600',
    cursor: loading || !text.trim() ? 'not-allowed' : 'pointer',
    width: '100%'
  };

  return (
    <form onSubmit={handleSubmit} style={formStyle}>
      <div>
        <label style={labelStyle}>Enter your text:</label>
        <textarea
          rows="5"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Type or paste your text here..."
          style={textareaStyle}
          disabled={loading}
        />
      </div>
      <button type="submit" style={buttonStyle} disabled={loading || !text.trim()}>
        {loading ? <Loader /> : 'Analyze Sentiment'}
      </button>
    </form>
  );
};

export default SentimentForm;