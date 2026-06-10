const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

function token() {
  return localStorage.getItem('neurodrive_token');
}

function toQuery(params = {}) {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      query.set(key, value);
    }
  });
  const text = query.toString();
  return text ? `?${text}` : '';
}

async function request(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  const body = options.body;

  if (body && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
  }
  const currentToken = token();
  if (options.auth !== false && currentToken) {
    headers.Authorization = `Bearer ${currentToken}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    body: body && !(body instanceof FormData) ? JSON.stringify(body) : body,
  });

  if (response.status === 204) {
    return null;
  }

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = Array.isArray(payload.detail)
      ? payload.detail.map((item) => item.msg).join(', ')
      : payload.detail || 'Request failed';
    throw new Error(message);
  }
  return payload;
}

export const api = {
  register: (payload) => request('/auth/register', { method: 'POST', body: payload, auth: false }),
  login: (payload) => request('/auth/login', { method: 'POST', body: payload, auth: false }),
  me: () => request('/auth/me'),
  updateMe: (payload) => request('/auth/me', { method: 'PATCH', body: payload }),
  cars: (params) => request(`/cars${toQuery(params)}`, { auth: false }),
  carReviews: (carId) => request(`/reviews/cars/${carId}`, { auth: false }),
  myCars: () => request('/cars/mine'),
  createCar: (payload) => request('/cars', { method: 'POST', body: payload }),
  submitCertification: (formData) => request('/certifications', { method: 'POST', body: formData }),
  myCertification: () => request('/certifications/me'),
  createBooking: (payload) => request('/bookings', { method: 'POST', body: payload }),
  bookings: () => request('/bookings'),
  checkout: (payload) => request('/payments/checkout', { method: 'POST', body: payload }),
  createReview: (payload) => request('/reviews', { method: 'POST', body: payload }),
  adminDashboard: () => request('/enterprise/admin/dashboard'),
  adminAnalytics: () => request('/enterprise/admin/analytics'),
  adminUsers: () => request('/enterprise/admin/users'),
  fraudSignals: () => request('/enterprise/admin/fraud'),
  auditLogs: () => request('/enterprise/admin/audit-logs'),
  coupons: () => request('/enterprise/admin/coupons'),
  createCoupon: (payload) => request('/enterprise/admin/coupons', { method: 'POST', body: payload }),
  submitKyc: (payload = {}) => request('/enterprise/compliance/kyc', { method: 'POST', body: payload }),
  myKyc: () => request('/enterprise/compliance/kyc/me'),
  submitDocument: (payload) => request('/enterprise/compliance/documents', { method: 'POST', body: payload }),
  myDocuments: () => request('/enterprise/compliance/documents'),
  wallet: () => request('/enterprise/wallet/me'),
  walletTransactions: () => request('/enterprise/wallet/me/transactions'),
  aiRecommendations: () => request('/enterprise/ai/recommendations'),
  aiPricing: (carId) => request(`/enterprise/ai/pricing/${carId}`),
  ownerAnalytics: () => request('/enterprise/owner/analytics'),
  supportTickets: () => request('/enterprise/support/tickets'),
  createSupportTicket: (payload) => request('/enterprise/support/tickets', { method: 'POST', body: payload }),
};

export const formatMoney = (cents, currency = 'USD') =>
  new Intl.NumberFormat(undefined, { style: 'currency', currency }).format((cents || 0) / 100);
