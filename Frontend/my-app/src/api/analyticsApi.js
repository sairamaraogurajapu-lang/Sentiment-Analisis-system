import axios from './axios';

export const analyticsApi = {
  getStats: async (days = 30) => {
    const response = await axios.get(`/stats/?days=${days}`);
    return response.data;
  },
};