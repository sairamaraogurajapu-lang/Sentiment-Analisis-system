import React from 'react'
import { LineChart as ReLineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { SENTIMENT_COLORS } from '../../utils/constants'
import { formatChartDate } from '../../utils/formatDate'

const LineChart = ({ data }) => {
  const chartData = data.map(item => ({
    date: formatChartDate(item.date),
    Positive: item.positive,
    Neutral: item.neutral,
    Negative: item.negative,
    total: item.total,
  }))

  return (
    <ResponsiveContainer width="100%" height={300}>
      <ReLineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" />
        <YAxis />
        <Tooltip />
        <Legend />
        <Line type="monotone" dataKey="Positive" stroke={SENTIMENT_COLORS.positive} strokeWidth={2} />
        <Line type="monotone" dataKey="Neutral" stroke={SENTIMENT_COLORS.neutral} strokeWidth={2} />
        <Line type="monotone" dataKey="Negative" stroke={SENTIMENT_COLORS.negative} strokeWidth={2} />
      </ReLineChart>
    </ResponsiveContainer>
  )
}

export default LineChart