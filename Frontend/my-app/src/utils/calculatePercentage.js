// src/utils/calculatePercentage.js

/**
 * Calculate percentage of a value relative to total
 * @param {number} value - The value to calculate percentage for
 * @param {number} total - The total value
 * @param {number} decimals - Number of decimal places (default: 1)
 * @returns {number} - Percentage value
 */
export const calculatePercentage = (value, total, decimals = 1) => {
  if (!total || total === 0) return 0;
  const percentage = (value / total) * 100;
  return parseFloat(percentage.toFixed(decimals));
};

/**
 * Calculate percentage change between two numbers
 * @param {number} current - Current value
 * @param {number} previous - Previous value
 * @param {number} decimals - Number of decimal places (default: 1)
 * @returns {number} - Percentage change
 */
export const calculatePercentageChange = (current, previous, decimals = 1) => {
  if (!previous || previous === 0) return current > 0 ? 100 : 0;
  const change = ((current - previous) / Math.abs(previous)) * 100;
  return parseFloat(change.toFixed(decimals));
};

/**
 * Calculate percentage distribution from an array of values
 * @param {Array<number>} values - Array of values
 * @param {number} decimals - Number of decimal places (default: 1)
 * @returns {Array<number>} - Array of percentages
 */
export const calculateDistribution = (values, decimals = 1) => {
  const total = values.reduce((sum, val) => sum + val, 0);
  if (total === 0) return values.map(() => 0);
  
  return values.map(value => 
    parseFloat(((value / total) * 100).toFixed(decimals))
  );
};

/**
 * Calculate weighted percentage
 * @param {number} value - The value
 * @param {number} weight - Weight factor
 * @param {number} total - Total value
 * @param {number} decimals - Number of decimal places (default: 1)
 * @returns {number} - Weighted percentage
 */
export const calculateWeightedPercentage = (value, weight, total, decimals = 1) => {
  if (!total || total === 0) return 0;
  const weightedValue = value * weight;
  const percentage = (weightedValue / total) * 100;
  return parseFloat(percentage.toFixed(decimals));
};

/**
 * Calculate confidence level based on value and threshold
 * @param {number} value - The value to check
 * @param {number} threshold - Threshold value (default: 0.7)
 * @returns {object} - Confidence level object
 */
export const calculateConfidenceLevel = (value, threshold = 0.7) => {
  if (value >= threshold) {
    return {
      level: 'High',
      color: '#10b981',
      icon: '✓',
      description: 'Very confident prediction'
    };
  } else if (value >= threshold - 0.2) {
    return {
      level: 'Medium',
      color: '#f59e0b',
      icon: '●',
      description: 'Moderately confident prediction'
    };
  } else {
    return {
      level: 'Low',
      color: '#ef4444',
      icon: '○',
      description: 'Low confidence prediction'
    };
  }
};

/**
 * Calculate sentiment score from probabilities
 * @param {object} probabilities - Object with sentiment probabilities
 * @returns {number} - Sentiment score (-1 to 1)
 */
export const calculateSentimentScore = (probabilities) => {
  const positive = probabilities.positive || 0;
  const negative = probabilities.negative || 0;
  const neutral = probabilities.neutral || 0;
  
  // Calculate weighted score
  const score = (positive - negative) * (1 - neutral);
  return parseFloat(score.toFixed(3));
};

/**
 * Calculate accuracy from confusion matrix
 * @param {object} confusionMatrix - Confusion matrix object
 * @returns {number} - Accuracy percentage
 */
export const calculateAccuracy = (confusionMatrix) => {
  const { truePositive, trueNegative, falsePositive, falseNegative } = confusionMatrix;
  const total = truePositive + trueNegative + falsePositive + falseNegative;
  if (total === 0) return 0;
  
  const correct = truePositive + trueNegative;
  return parseFloat(((correct / total) * 100).toFixed(2));
};

/**
 * Calculate precision, recall, and F1 score
 * @param {object} metrics - Object with truePositive, falsePositive, falseNegative
 * @returns {object} - Precision, recall, and F1 score
 */
export const calculatePrecisionRecallF1 = (metrics) => {
  const { truePositive, falsePositive, falseNegative } = metrics;
  
  const precision = truePositive + falsePositive === 0 
    ? 0 
    : truePositive / (truePositive + falsePositive);
    
  const recall = truePositive + falseNegative === 0 
    ? 0 
    : truePositive / (truePositive + falseNegative);
    
  const f1Score = precision + recall === 0 
    ? 0 
    : 2 * (precision * recall) / (precision + recall);
  
  return {
    precision: parseFloat((precision * 100).toFixed(2)),
    recall: parseFloat((recall * 100).toFixed(2)),
    f1Score: parseFloat((f1Score * 100).toFixed(2))
  };
};

/**
 * Calculate growth rate between periods
 * @param {Array<number>} values - Array of values over time
 * @returns {Array<number>} - Growth rates between periods
 */
export const calculateGrowthRate = (values, decimals = 1) => {
  const growthRates = [];
  
  for (let i = 1; i < values.length; i++) {
    const previous = values[i - 1];
    const current = values[i];
    
    if (previous === 0) {
      growthRates.push(current > 0 ? 100 : 0);
    } else {
      const growth = ((current - previous) / previous) * 100;
      growthRates.push(parseFloat(growth.toFixed(decimals)));
    }
  }
  
  return growthRates;
};

/**
 * Calculate moving average
 * @param {Array<number>} values - Array of values
 * @param {number} window - Window size for moving average
 * @returns {Array<number>} - Moving averages
 */
export const calculateMovingAverage = (values, window = 3) => {
  const movingAverages = [];
  
  for (let i = 0; i <= values.length - window; i++) {
    const sum = values.slice(i, i + window).reduce((a, b) => a + b, 0);
    movingAverages.push(sum / window);
  }
  
  return movingAverages.map(avg => parseFloat(avg.toFixed(2)));
};

/**
 * Calculate percentile of a value
 * @param {Array<number>} values - Array of values
 * @param {number} percentile - Percentile to calculate (0-100)
 * @returns {number} - Percentile value
 */
export const calculatePercentile = (values, percentile) => {
  if (!values.length) return 0;
  
  const sorted = [...values].sort((a, b) => a - b);
  const index = (percentile / 100) * (sorted.length - 1);
  const lower = Math.floor(index);
  const upper = Math.ceil(index);
  
  if (lower === upper) return sorted[lower];
  
  return sorted[lower] + (sorted[upper] - sorted[lower]) * (index - lower);
};

/**
 * Calculate standard deviation
 * @param {Array<number>} values - Array of values
 * @returns {number} - Standard deviation
 */
export const calculateStandardDeviation = (values) => {
  if (!values.length) return 0;
  
  const mean = values.reduce((sum, val) => sum + val, 0) / values.length;
  const squaredDiffs = values.map(value => Math.pow(value - mean, 2));
  const variance = squaredDiffs.reduce((sum, diff) => sum + diff, 0) / values.length;
  
  return parseFloat(Math.sqrt(variance).toFixed(3));
};

/**
 * Calculate confidence interval
 * @param {Array<number>} values - Array of values
 * @param {number} confidence - Confidence level (default: 0.95)
 * @returns {object} - Confidence interval object
 */
export const calculateConfidenceInterval = (values, confidence = 0.95) => {
  if (!values.length) return { lower: 0, upper: 0, margin: 0 };
  
  const mean = values.reduce((sum, val) => sum + val, 0) / values.length;
  const stdDev = calculateStandardDeviation(values);
  const zScore = confidence === 0.95 ? 1.96 : confidence === 0.99 ? 2.576 : 1.645;
  
  const marginOfError = zScore * (stdDev / Math.sqrt(values.length));
  
  return {
    lower: parseFloat((mean - marginOfError).toFixed(3)),
    upper: parseFloat((mean + marginOfError).toFixed(3)),
    margin: parseFloat(marginOfError.toFixed(3)),
    mean: parseFloat(mean.toFixed(3))
  };
};

/**
 * Calculate sentiment trend direction
 * @param {Array<number>} sentimentScores - Array of sentiment scores
 * @returns {string} - Trend direction (increasing, decreasing, stable)
 */
export const calculateTrendDirection = (sentimentScores) => {
  if (sentimentScores.length < 2) return 'stable';
  
  const firstHalf = sentimentScores.slice(0, Math.floor(sentimentScores.length / 2));
  const secondHalf = sentimentScores.slice(Math.floor(sentimentScores.length / 2));
  
  const firstAvg = firstHalf.reduce((a, b) => a + b, 0) / firstHalf.length;
  const secondAvg = secondHalf.reduce((a, b) => a + b, 0) / secondHalf.length;
  
  const change = ((secondAvg - firstAvg) / Math.abs(firstAvg)) * 100;
  
  if (change > 10) return 'increasing';
  if (change < -10) return 'decreasing';
  return 'stable';
};

/**
 * Format percentage for display
 * @param {number} value - Value to format
 * @param {number} decimals - Number of decimal places (default: 1)
 * @param {boolean} showSign - Whether to show + sign for positive values
 * @returns {string} - Formatted percentage string
 */
export const formatPercentage = (value, decimals = 1, showSign = false) => {
  const formatted = value.toFixed(decimals);
  const sign = showSign && value > 0 ? '+' : '';
  return `${sign}${formatted}%`;
};

/**
 * Calculate percentage of total with rounding
 * @param {number} value - Value to calculate
 * @param {number} total - Total value
 * @returns {number} - Rounded percentage
 */
export const calculateRoundedPercentage = (value, total) => {
  if (!total || total === 0) return 0;
  return Math.round((value / total) * 100);
};

/**
 * Calculate cumulative percentage
 * @param {Array<number>} values - Array of values
 * @returns {Array<number>} - Cumulative percentages
 */
export const calculateCumulativePercentage = (values) => {
  const total = values.reduce((sum, val) => sum + val, 0);
  if (total === 0) return values.map(() => 0);
  
  let cumulative = 0;
  return values.map(value => {
    cumulative += value;
    return parseFloat(((cumulative / total) * 100).toFixed(1));
  });
};

/**
 * Calculate percentage rank of a value in an array
 * @param {Array<number>} values - Array of values
 * @param {number} value - Value to find rank for
 * @returns {number} - Percentage rank (0-100)
 */
export const calculatePercentageRank = (values, value) => {
  if (!values.length) return 0;
  
  const countLess = values.filter(v => v < value).length;
  const countEqual = values.filter(v => v === value).length;
  
  const rank = (countLess + 0.5 * countEqual) / values.length;
  return parseFloat((rank * 100).toFixed(1));
};

// Export all functions as default object
export default {
  calculatePercentage,
  calculatePercentageChange,
  calculateDistribution,
  calculateWeightedPercentage,
  calculateConfidenceLevel,
  calculateSentimentScore,
  calculateAccuracy,
  calculatePrecisionRecallF1,
  calculateGrowthRate,
  calculateMovingAverage,
  calculatePercentile,
  calculateStandardDeviation,
  calculateConfidenceInterval,
  calculateTrendDirection,
  formatPercentage,
  calculateRoundedPercentage,
  calculateCumulativePercentage,
  calculatePercentageRank
};