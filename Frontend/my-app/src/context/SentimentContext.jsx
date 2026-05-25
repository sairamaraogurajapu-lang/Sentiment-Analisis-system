import React, { createContext, useState, useContext } from 'react';
import { sentimentApi } from '../api/sentimentApi';
import { analyticsApi } from '../api/analyticsApi';
import toast from 'react-hot-toast';

const SentimentContext = createContext();

export const useSentiment = () => {
  const context = useContext(SentimentContext);
  if (!context) {
    throw new Error('useSentiment must be used within SentimentProvider');
  }
  return context;
};

export const SentimentProvider = ({ children }) => {
  const [loading, setLoading] = useState(false);
  const [currentPrediction, setCurrentPrediction] = useState(null);
  const [history, setHistory] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [totalPredictions, setTotalPredictions] = useState(0);

  const predictSentiment = async (text) => {
    setLoading(true);
    try {
      const result = await sentimentApi.predict(text);
      setCurrentPrediction(result);
      toast.success('Sentiment analyzed successfully!');
      return result;
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to analyze sentiment');
      throw error;
    } finally {
      setLoading(false);
    }
  };

  const fetchHistory = async () => {
    setLoading(true);
    try {
      const result = await sentimentApi.getHistory();
      setHistory(result.items || []);
      setTotalPredictions(result.total || 0);
    } catch (error) {
      toast.error('Failed to fetch history');
    } finally {
      setLoading(false);
    }
  };

  const fetchAnalytics = async (days = 30) => {
    setLoading(true);
    try {
      const result = await analyticsApi.getStats(days);
      setAnalytics(result);
    } catch (error) {
      toast.error('Failed to fetch analytics');
    } finally {
      setLoading(false);
    }
  };

  const deletePrediction = async (id) => {
    try {
      await sentimentApi.deletePrediction(id);
      toast.success('Prediction deleted successfully');
      await fetchHistory();
    } catch (error) {
      toast.error('Failed to delete prediction');
    }
  };

  const clearCurrentPrediction = () => {
    setCurrentPrediction(null);
  };

  return (
    <SentimentContext.Provider
      value={{
        loading,
        currentPrediction,
        history,
        analytics,
        totalPredictions,
        predictSentiment,
        fetchHistory,
        fetchAnalytics,
        deletePrediction,
        clearCurrentPrediction,
      }}
    >
      {children}
    </SentimentContext.Provider>
  );
};