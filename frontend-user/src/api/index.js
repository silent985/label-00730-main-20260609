import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

// 设置认证 token
export const setAuthToken = (token) => {
  if (token) {
    api.defaults.headers.common["Authorization"] = `Bearer ${token}`;
    localStorage.setItem("token", token);
  } else {
    delete api.defaults.headers.common["Authorization"];
    localStorage.removeItem("token");
  }
};

// 初始化时从 localStorage 恢复 token
const savedToken = localStorage.getItem("token");
if (savedToken) {
  api.defaults.headers.common["Authorization"] = `Bearer ${savedToken}`;
}

// 请求拦截器 - 确保每次请求都携带最新的 token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");
    if (token && !config.headers["Authorization"]) {
      config.headers["Authorization"] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

// 响应拦截器
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    // 只有在非登录/注册接口返回401时才清除token并跳转
    const isAuthRequest = error.config?.url?.includes("/auth/");
    if (!isAuthRequest && error.response?.status === 401) {
      delete api.defaults.headers.common["Authorization"];
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      setTimeout(() => {
        window.location.href = "/login";
      }, 100);
    }
    return Promise.reject(error.response?.data || error);
  },
);

// 认证相关
export const authApi = {
  login: (data) => api.post("/auth/login", data),
  register: (data) => api.post("/auth/register", data),
  getMe: () => api.get("/auth/me"),
  logout: () => api.post("/auth/logout"),
};

// 游戏相关
export const gameApi = {
  getGames: (params) => api.get("/games", { params }),
  getFeatured: (limit = 6) => api.get("/games/featured", { params: { limit } }),
  getCategories: () => api.get("/games/categories"),
  getGame: (id) => api.get(`/games/${id}`),
  getReviews: (id, params) => api.get(`/games/${id}/reviews`, { params }),
  getMyReview: (id) => api.get(`/games/${id}/reviews/my`),
  canReview: (id) => api.get(`/games/${id}/can-review`),
  createReview: (id, data) => api.post(`/games/${id}/reviews`, data),
  updateReview: (id, data) => api.put(`/games/reviews/${id}`, data),
  deleteReview: (id) => api.delete(`/games/reviews/${id}`),
};

// 购物车相关
export const cartApi = {
  getCart: () => api.get("/cart"),
  addItem: (data) => api.post("/cart", data),
  updateItem: (id, data) => api.put(`/cart/${id}`, data),
  removeItem: (id) => api.delete(`/cart/${id}`),
  clearCart: () => api.delete("/cart"),
};

// 订单相关
export const orderApi = {
  getOrders: (params) => api.get("/orders", { params }),
  getOrder: (id) => api.get(`/orders/${id}`),
  createOrder: (data) => api.post("/orders", data),
  createFromCart: (data) => api.post("/orders/from-cart", data),
  cancelOrder: (id) => api.post(`/orders/${id}/cancel`),
  payOrder: (id, data) => api.post(`/orders/${id}/pay`, data),
  confirmReceive: (id) => api.post(`/orders/${id}/confirm`),
};

export default api;
