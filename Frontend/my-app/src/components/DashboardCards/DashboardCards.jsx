// src/components/DashboardCards/DashboardCards.jsx (without CSS import)
import React from 'react'
import { TrendingUp, ThumbsUp, ThumbsDown, Minus } from 'lucide-react'

const DashboardCards = ({ distribution, confidence_stats }) => {
  const total = distribution.total || 0
  const positivePercent = total > 0 ? (distribution.positive / total * 100).toFixed(1) : 0
  const negativePercent = total > 0 ? (distribution.negative / total * 100).toFixed(1) : 0
  const neutralPercent = total > 0 ? (distribution.neutral / total * 100).toFixed(1) : 0

  const cards = [
    {
      title: 'Total Predictions',
      value: total,
      icon: TrendingUp,
      color: '#667eea',
      bgColor: '#667eea20'
    },
    {
      title: 'Positive',
      value: distribution.positive || 0,
      icon: ThumbsUp,
      color: '#10b981',
      bgColor: '#10b98120',
      percent: positivePercent,
    },
    {
      title: 'Negative',
      value: distribution.negative || 0,
      icon: ThumbsDown,
      color: '#ef4444',
      bgColor: '#ef444420',
      percent: negativePercent,
    },
    {
      title: 'Neutral',
      value: distribution.neutral || 0,
      icon: Minus,
      color: '#6b7280',
      bgColor: '#6b728020',
      percent: neutralPercent,
    },
  ]

  const styles = {
    container: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
      gap: '1.5rem',
      marginBottom: '2rem'
    },
    card: {
      background: 'white',
      padding: '1.5rem',
      borderRadius: '12px',
      borderTop: '4px solid',
      boxShadow: '0 2px 10px rgba(0,0,0,0.08)',
      transition: 'transform 0.3s ease, box-shadow 0.3s ease'
    },
    cardHeader: {
      display: 'flex',
      alignItems: 'center',
      gap: '1rem',
      marginBottom: '1rem'
    },
    cardIcon: {
      width: '48px',
      height: '48px',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      borderRadius: '12px'
    },
    cardTitle: {
      margin: 0,
      fontSize: '0.9rem',
      fontWeight: 600,
      color: '#718096',
      textTransform: 'uppercase',
      letterSpacing: '0.5px'
    },
    cardValue: {
      fontSize: '2rem',
      fontWeight: 'bold',
      color: '#2d3748',
      marginBottom: '0.5rem'
    },
    cardPercent: {
      fontSize: '0.875rem',
      fontWeight: 500
    }
  }

  return (
    <div style={styles.container}>
      {cards.map((card, index) => {
        const Icon = card.icon
        return (
          <div 
            key={index} 
            style={{ ...styles.card, borderTopColor: card.color }}
            onMouseEnter={(e) => {
              e.currentTarget.style.transform = 'translateY(-5px)'
              e.currentTarget.style.boxShadow = '0 4px 20px rgba(0,0,0,0.12)'
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.transform = 'translateY(0)'
              e.currentTarget.style.boxShadow = '0 2px 10px rgba(0,0,0,0.08)'
            }}
          >
            <div style={styles.cardHeader}>
              <div style={{ ...styles.cardIcon, background: card.bgColor, color: card.color }}>
                <Icon size={24} />
              </div>
              <h3 style={styles.cardTitle}>{card.title}</h3>
            </div>
            <div style={styles.cardValue}>{card.value}</div>
            {card.percent && (
              <div style={{ ...styles.cardPercent, color: card.color }}>
                {card.percent}% of total
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}

export default DashboardCards