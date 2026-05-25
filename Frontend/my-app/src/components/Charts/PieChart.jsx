import React from 'react'
import { PieChart as RePieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts'
import { SENTIMENT_COLORS, SENTIMENT_LABELS } from '../../utils/constants'

const PieChart = ({ data }) => {
  const chartData = Object.entries(data).map(([key, value]) => ({
    name: SENTIMENT_LABELS[key],
    value: value,
    sentiment: key,
  }))

  return (
    <ResponsiveContainer width="100%" height={300}>
      <RePieChart>
        <Pie
          data={chartData}
          cx="50%"
          cy="50%"
          labelLine={false}
          label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
          outerRadius={80}
          fill="#8884d8"
          dataKey="value"
        >
          {chartData.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={SENTIMENT_COLORS[entry.sentiment]} />
          ))}
        </Pie>
        <Tooltip />
        <Legend />
      </RePieChart>
    </ResponsiveContainer>
  )
}

export default PieChart