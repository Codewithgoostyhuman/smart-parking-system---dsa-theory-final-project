
import api from './api';

export const parkingService = {
  // Create a new parking request
  createRequest: async (vehicleId, zoneId) => {
    try {
      const response = await api.post('/parking/request', {
        vehicle_id: vehicleId,
        requested_zone_id: zoneId
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Get status of a specific request
  getRequestStatus: async (requestId) => {
    try {
      const response = await api.get(`/parking/status/${requestId}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Occupy a spot (Simulates driving into the spot)
  occupySpot: async (requestId) => {
    try {
      const response = await api.post(`/parking/occupy/${requestId}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Release a spot (Leaving)
  releaseSpot: async (requestId) => {
    try {
      const response = await api.post(`/parking/release/${requestId}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Cancel a request
  cancelRequest: async (requestId) => {
    try {
      const response = await api.post(`/parking/cancel/${requestId}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Get all zones (for selection)
  getAllZones: async () => {
    try {
      const response = await api.get('/parking/zones');
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },
  
  // Get vehicle info (to check active request)
  // Get vehicle info (to check active request)
  getVehicle: async (vehicleId) => {
    try {
        const response = await api.get(`/vehicles/${vehicleId}`);
        return response.data;
    } catch (error) {
        throw error.response?.data || error.message;
    }
  },

  // Register a new vehicle
  registerVehicle: async (vehicleData) => {
    try {
        const response = await api.post('/vehicles/register', vehicleData);
        return response.data;
    } catch (error) {
        throw error.response?.data || error.message;
    }
  },
  
  // Add funds to vehicle
  addFunds: async (vehicleId, amount) => {
    try {
        const response = await api.post(`/vehicles/${vehicleId}/add_funds`, { amount });
        return response.data;
    } catch (error) {
        throw error.response?.data || error.message;
    }
  },

  // Get vehicle history
  getVehicleHistory: async (vehicleId) => {
    try {
        const response = await api.get(`/vehicles/${vehicleId}/history`);
        return response.data;
    } catch (error) {
        throw error.response?.data || error.message;
    }
  }
};
