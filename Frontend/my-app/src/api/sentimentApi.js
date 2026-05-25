import axios from './axios';

export const sentimentApi = {
  predict: async (text) => {
    const response = await axios.post('/predict/', { text });
    return response.data;
  },

  getHistory: async (page = 1, perPage = 20) => {
    const response = await axios.get(`/history/?page=${page}&per_page=${perPage}`);
    return response.data;
  },

  deletePrediction: async (id) => {
    const response = await axios.delete(`/history/${id}`);
    return response.data;
  },
};