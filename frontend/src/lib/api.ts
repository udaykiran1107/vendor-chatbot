import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8787';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 second timeout
});

// Add request interceptor for debugging
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Add response interceptor for debugging
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.data);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Types
export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

export interface ChatResponse {
  status: string;
  response: string;
  payment_link?: string;
  order_id?: string;
}

export interface VendorData {
  vendor_id: string;
  vendor_name: string;
  email: string;
}

// API Functions
export const chatAPI = {
  sendMessage: async (
    message: string,
    vendorId: string,
    vendorName: string,
    chatHistory: ChatMessage[]
  ): Promise<ChatResponse> => {
    const response = await api.post('/chat', {
      message,
      vendor_id: vendorId,
      vendor_name: vendorName,
      chat_history: chatHistory,
    });
    return response.data;
  },

  uploadImage: async (
    imageData: string,
    filename: string,
    vendorId: string,
    vendorName: string,
    chatHistory: ChatMessage[]
  ): Promise<ChatResponse> => {
    const response = await api.post('/chat/image', {
      image_data: imageData,
      filename,
      vendor_id: vendorId,
      vendor_name: vendorName,
      chat_history: chatHistory,
    });
    return response.data;
  },

  uploadExcel: async (
    excelData: string,
    filename: string,
    vendorId: string,
    vendorName: string,
    chatHistory: ChatMessage[]
  ): Promise<ChatResponse> => {
    const response = await api.post('/chat/excel', {
      excel_data: excelData,
      filename,
      vendor_id: vendorId,
      vendor_name: vendorName,
      chat_history: chatHistory,
    });
    return response.data;
  },

  getOrders: async (vendorId: string) => {
    const response = await api.get(`/orders/${vendorId}`);
    return response.data;
  },
};

export const authAPI = {
  login: async (email: string, vendorId: string) => {
    const response = await api.post('/vendor/login', {
      email,
      vendor_id: vendorId,
    });
    return response.data;
  },

  register: async (name: string, email: string) => {
    const response = await api.post('/vendor/register', {
      name,
      email,
    });
    return response.data;
  },

  verifyOTP: async (name: string, email: string, otp: string) => {
    const response = await api.post('/vendor/verify', {
      name,
      email,
      code: otp,
    });
    return response.data;
  },
};
