// src/components/HistoryTable/HistoryTable.jsx
import React, { useEffect, useCallback } from 'react'
import { useSentiment } from '../../context/SentimentContext'
import { formatRelativeTime } from '../../utils/formatDate'
import { SENTIMENT_COLORS, SENTIMENT_LABELS } from '../../utils/constants'
import { Trash2 } from 'lucide-react'
import Loader from '../Loader/Loader'
import './HistoryTable.css'

const HistoryTable = () => {
  const { history, loading, fetchHistory, deletePrediction, totalPredictions } = useSentiment()

  // Wrap fetchHistory in useCallback to prevent infinite loops
  const loadHistory = useCallback(() => {
    fetchHistory()
  }, [fetchHistory])

  useEffect(() => {
    loadHistory()
  }, [loadHistory]) // Now using loadHistory as dependency

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this prediction?')) {
      await deletePrediction(id)
    }
  }

  if (loading && history.length === 0) {
    return <Loader />
  }

  if (history.length === 0) {
    return (
      <div className="history-empty">
        <p>No predictions yet. Try analyzing some text!</p>
      </div>
    )
  }

  return (
    <div className="history-container">
      <div className="history-header">
        <h3>Prediction History</h3>
        <p>Total predictions: {totalPredictions}</p>
      </div>

      <div className="table-responsive">
        <table className="history-table">
          <thead>
            <tr>
              <th>Text</th>
              <th>Sentiment</th>
              <th>Confidence</th>
              <th>Time</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {history.map((item) => (
              <tr key={item.id}>
                <td className="text-cell">{item.text}</td>
                <td>
                  <span 
                    className="sentiment-badge-small"
                    style={{ background: SENTIMENT_COLORS[item.sentiment] }}
                  >
                    {SENTIMENT_LABELS[item.sentiment]}
                  </span>
                </td>
                <td>{(item.confidence * 100).toFixed(1)}%</td>
                <td>{formatRelativeTime(item.timestamp)}</td>
                <td>
                  <button 
                    className="delete-btn"
                    onClick={() => handleDelete(item.id)}
                  >
                    <Trash2 size={16} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default HistoryTable