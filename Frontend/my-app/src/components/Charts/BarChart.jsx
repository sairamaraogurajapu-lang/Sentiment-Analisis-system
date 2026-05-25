// src/components/Charts/BarChart.jsx (Ultra-simple version)
import React from 'react'
import { BarChart as ReBarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

const BarChart = ({ data }) => {
  const chartData = [
    { name: 'Positive', count: data?.positive || 0, fill: '#10b981' },
    { name: 'Neutral', count: data?.neutral || 0, fill: '#6b7280' },
    { name: 'Negative', count: data?.negative || 0, fill: '#ef4444' },
  ]

  return (
    <ResponsiveContainer width="100%" height={300}>
      <ReBarChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="name" />
        <YAxis />
        <Tooltip />
        <Bar dataKey="count" radius={[4, 4, 0, 0]}>
          {chartData.map((entry, index) => (
            <Bar 
              key={index}
              dataKey="count"
              fill={entry.fill}
            />
          ))}
        </Bar>
      </ReBarChart>
    </ResponsiveContainer>
  )
}

export default BarChart