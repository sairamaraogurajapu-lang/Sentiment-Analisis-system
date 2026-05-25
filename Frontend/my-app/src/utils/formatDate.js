import { format, formatDistanceToNow } from 'date-fns'

export const formatDate = (dateString) => {
  const date = new Date(dateString)
  return format(date, 'MMM dd, yyyy HH:mm:ss')
}

export const formatRelativeTime = (dateString) => {
  const date = new Date(dateString)
  return formatDistanceToNow(date, { addSuffix: true })
}

export const formatChartDate = (dateString) => {
  const date = new Date(dateString)
  return format(date, 'MMM dd')
}