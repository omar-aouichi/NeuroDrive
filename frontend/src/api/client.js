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

  cancellationPolicies: () => request('/enterprise/cancellation-policies', { auth: false }),
  insuranceProducts: () => request('/enterprise/insurance-products', { auth: false }),
  ownerReady: (bookingId) => request(`/bookings/${bookingId}/owner-ready`, { method: 'PATCH' }),
  pickupStart: (bookingId) => request(`/bookings/${bookingId}/pickup/start`, { method: 'PATCH' }),
  pickupInspection: (bookingId, payload) => request(`/bookings/${bookingId}/pickup/inspection`, { method: 'POST', body: payload }),
  returnStart: (bookingId) => request(`/bookings/${bookingId}/return/start`, { method: 'PATCH' }),
  returnInspection: (bookingId, payload) => request(`/bookings/${bookingId}/return/inspection`, { method: 'POST', body: payload }),
  bookingInspections: (bookingId) => request(`/bookings/${bookingId}/inspections`),
  bookingContract: (bookingId) => request(`/bookings/${bookingId}/contract`),
  notifications: () => request('/enterprise/notifications'),
  markNotificationRead: (notificationId) => request(`/enterprise/notifications/${notificationId}/read`, { method: 'PATCH' }),
  deposits: () => request('/enterprise/deposits'),
  depositTransactions: (depositId) => request(`/enterprise/deposits/${depositId}/transactions`),
  damageClaims: () => request('/enterprise/damage-claims'),
  createDamageClaim: (payload) => request('/enterprise/damage-claims', { method: 'POST', body: payload }),
  respondDamageClaim: (claimId, payload) => request(`/enterprise/damage-claims/${claimId}/respond`, { method: 'PATCH', body: payload }),
  decideDamageClaim: (claimId, payload) => request(`/enterprise/admin/damage-claims/${claimId}/decision`, { method: 'PATCH', body: payload }),
  ownerAdvancedAnalytics: () => request('/enterprise/owner/advanced-analytics'),
  ownerMaintenance: () => request('/enterprise/owner/maintenance'),
  createMaintenance: (payload) => request('/enterprise/owner/maintenance', { method: 'POST', body: payload }),
  ownerVerificationProfile: () => request('/enterprise/owner/verification-profile'),
  favoriteCars: () => request('/enterprise/marketplace/favorites'),
  saveFavoriteCar: (carId) => request(`/enterprise/marketplace/favorites/${carId}`, { method: 'POST' }),
  savedSearches: () => request('/enterprise/marketplace/saved-searches'),
  createSavedSearch: (payload) => request('/enterprise/marketplace/saved-searches', { method: 'POST', body: payload }),
  recentlyViewed: () => request('/enterprise/marketplace/recently-viewed'),
  markRecentlyViewed: (carId) => request(`/enterprise/marketplace/recently-viewed/${carId}`, { method: 'POST' }),
  compareCars: (carIds) => request(`/enterprise/marketplace/compare?${carIds.map((id) => `car_ids=${encodeURIComponent(id)}`).join('&')}`, { auth: false }),
  localizationBundle: () => request('/enterprise/localization/bundle', { auth: false }),
  moderationQueue: () => request('/enterprise/admin/moderation-queue'),
  financialControl: () => request('/enterprise/admin/financial-control'),
  securityEvents: () => request('/enterprise/admin/security-events'),
  createInsuranceProduct: (payload) => request('/enterprise/admin/insurance-products', { method: 'POST', body: payload }),
  impersonationSessions: () => request('/enterprise/admin/impersonation'),
  startImpersonation: (payload) => request('/enterprise/admin/impersonation', { method: 'POST', body: payload }),
  blacklistEntries: () => request('/enterprise/admin/blacklist'),
  createBlacklistEntry: (payload) => request('/enterprise/admin/blacklist', { method: 'POST', body: payload }),
  noShowRecords: () => request('/enterprise/bookings/no-shows'),
  markNoShow: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/no-show`, { method: 'POST', body: payload }),
  runLateReturnAutomation: (bookingId) => request(`/enterprise/bookings/${bookingId}/late-return/automation`, { method: 'PATCH' }),
  bookingTimeline: (bookingId) => request(`/enterprise/bookings/${bookingId}/timeline`),
  ownerExtras: () => request('/enterprise/owner/extras'),
  marketplaceExtras: (carId) => request(`/enterprise/marketplace/extras${toQuery({ car_id: carId })}`, { auth: false }),
  createExtraService: (payload) => request('/enterprise/owner/extras', { method: 'POST', body: payload }),
  addBookingExtra: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/extras`, { method: 'POST', body: payload }),
  bookingExtras: (bookingId) => request(`/enterprise/bookings/${bookingId}/extras`),
  addExtraDriver: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/extra-drivers`, { method: 'POST', body: payload }),
  bookingExtraDrivers: (bookingId) => request(`/enterprise/bookings/${bookingId}/extra-drivers`),
  decideExtraDriver: (driverId, payload) => request(`/enterprise/extra-drivers/${driverId}/decision`, { method: 'PATCH', body: payload }),
  businessAccounts: () => request('/enterprise/business/accounts'),
  createBusinessAccount: (payload) => request('/enterprise/business/accounts', { method: 'POST', body: payload }),
  longTermRentals: () => request('/enterprise/long-term-rentals'),
  createLongTermRental: (payload) => request('/enterprise/long-term-rentals', { method: 'POST', body: payload }),
  renewLongTermRental: (requestId) => request(`/enterprise/long-term-rentals/${requestId}/renew`, { method: 'PATCH' }),
  demandCalendar: (city) => request(`/enterprise/owner/demand-calendar${toQuery({ city })}`),
  createDemandSignal: (payload) => request('/enterprise/admin/demand-signals', { method: 'POST', body: payload }),
  pricingRecommendations: () => request('/enterprise/owner/pricing-recommendations'),
  generatePricingRecommendations: () => request('/enterprise/owner/pricing-recommendations/generate', { method: 'POST' }),
  availabilityConflicts: () => request('/enterprise/admin/availability-conflicts'),
  scanAvailabilityConflicts: () => request('/enterprise/admin/availability-conflicts/scan', { method: 'POST' }),
  activityHeatmap: () => request('/enterprise/admin/activity-heatmap'),
  ownerQualityMetrics: () => request('/enterprise/owner/quality-metrics'),
  renterTrustBadge: () => request('/enterprise/renters/me/trust-badge'),
  searchAlerts: () => request('/enterprise/marketplace/search-alerts'),
  createSearchAlert: (payload) => request('/enterprise/marketplace/search-alerts', { method: 'POST', body: payload }),
  rankedCars: () => request('/enterprise/marketplace/ranked-cars', { auth: false }),
  reasonCodes: () => request('/enterprise/admin/reason-codes'),
  createReasonCode: (payload) => request('/enterprise/admin/reason-codes', { method: 'POST', body: payload }),
  exportReports: () => request('/enterprise/admin/export-reports'),
  createExportReport: (payload) => request('/enterprise/admin/export-reports', { method: 'POST', body: payload }),
  webhooks: () => request('/enterprise/admin/webhooks'),
  createWebhook: (payload) => request('/enterprise/admin/webhooks', { method: 'POST', body: payload }),
  testWebhook: (endpointId) => request(`/enterprise/admin/webhooks/${endpointId}/test`, { method: 'POST' }),
  webhookDeliveries: () => request('/enterprise/admin/webhook-deliveries'),
  mobileDevices: () => request('/enterprise/mobile/devices'),
  registerMobileDevice: (payload) => request('/enterprise/mobile/devices', { method: 'POST', body: payload }),
  createMobileSession: (params = {}) => request(`/enterprise/mobile/sessions${toQuery(params)}`, { method: 'POST' }),
  createHandoverQr: (bookingId, payload = {}) => request(`/enterprise/bookings/${bookingId}/handover-qr`, { method: 'POST', body: payload }),
  scanHandoverQr: (payload) => request('/enterprise/bookings/handover-qr/scan', { method: 'POST', body: payload }),
  createContractVersion: (bookingId, payload = {}) => request(`/enterprise/bookings/${bookingId}/contract-versions`, { method: 'POST', body: payload }),
  contractVersions: (contractId) => request(`/enterprise/contracts/${contractId}/versions`),
  runVehicleIdentityCheck: (carId, payload = {}) => request(`/enterprise/owner/vehicles/${carId}/identity-check`, { method: 'POST', body: payload }),
  vehiclePlateHistory: (carId) => request(`/enterprise/owner/vehicles/${carId}/plate-history`),
  recordCancellation: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/cancellation-records`, { method: 'POST', body: payload }),
  requestTripExtension: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/extensions`, { method: 'POST', body: payload }),
  bookingExtensions: (bookingId) => request(`/enterprise/bookings/${bookingId}/extensions`),
  decideTripExtension: (extensionId, payload) => request(`/enterprise/extensions/${extensionId}/decision`, { method: 'PATCH', body: payload }),
  createEmergencyCase: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/emergency`, { method: 'POST', body: payload }),
  createLostItemReport: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/lost-items`, { method: 'POST', body: payload }),
  lostItems: () => request('/enterprise/lost-items'),
  proposeReplacement: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/replacement-offers`, { method: 'POST', body: payload }),
  decideReplacement: (offerId, payload) => request(`/enterprise/replacement-offers/${offerId}/decision`, { method: 'PATCH', body: payload }),
  similarCars: (carId, params = {}) => request(`/enterprise/vehicles/${carId}/similar${toQuery(params)}`, { auth: false }),
  reportReview: (reviewId, payload) => request(`/enterprise/reviews/${reviewId}/report`, { method: 'POST', body: payload }),
  priceBreakdown: (bookingId) => request(`/enterprise/bookings/${bookingId}/price-breakdown`),
  createCalendarSync: (carId, payload) => request(`/enterprise/owner/vehicles/${carId}/calendar-sync`, { method: 'POST', body: payload }),
  calendarSyncs: (carId) => request(`/enterprise/owner/vehicles/${carId}/calendar-sync`),
  ownerChecklist: (carId) => request(`/enterprise/owner/vehicles/${carId}/checklist`),
  vehicleQualityScore: (carId) => request(`/enterprise/admin/vehicles/${carId}/quality-score`),
  createEligibilityRule: (payload) => request('/enterprise/admin/eligibility-rules', { method: 'POST', body: payload }),
  eligibilityRules: () => request('/enterprise/admin/eligibility-rules'),
  dynamicDepositQuote: (carId, days = 1) => request(`/enterprise/vehicles/${carId}/deposit-quote${toQuery({ days })}`),
  ownerPayouts: () => request('/enterprise/owner/payouts'),
  scheduleOwnerPayout: (bookingId) => request(`/enterprise/admin/payouts/${bookingId}/schedule`, { method: 'POST' }),
  approveOwnerPayout: (payoutId) => request(`/enterprise/admin/payouts/${payoutId}/approve`, { method: 'PATCH' }),
  platformHealth: () => request('/enterprise/admin/platform-health'),
  featureFlags: () => request('/enterprise/admin/feature-flags'),
  createFeatureFlag: (payload) => request('/enterprise/admin/feature-flags', { method: 'POST', body: payload }),
  acceptTerms: (payload) => request('/enterprise/legal/terms-acceptance', { method: 'POST', body: payload }),
  termsAcceptance: () => request('/enterprise/legal/terms-acceptance'),
  privacyRequests: () => request('/enterprise/privacy/requests'),
  createPrivacyRequest: (payload) => request('/enterprise/privacy/requests', { method: 'POST', body: payload }),
  privacyPreferences: () => request('/enterprise/privacy/preferences'),
  updatePrivacyPreferences: (payload) => request('/enterprise/privacy/preferences', { method: 'PATCH', body: payload }),
  adminSimulations: () => request('/enterprise/admin/simulations'),
  createAdminSimulation: (payload) => request('/enterprise/admin/simulations', { method: 'POST', body: payload }),
  seoPages: (params = {}) => request(`/enterprise/seo-pages${toQuery(params)}`, { auth: false }),
  createSeoPage: (payload) => request('/enterprise/admin/seo-pages', { method: 'POST', body: payload }),
  damageComparisons: () => request('/enterprise/admin/damage-comparisons'),
  createDamageComparison: (bookingId, payload = {}) => request(`/enterprise/bookings/${bookingId}/damage-comparison`, { method: 'POST', body: payload }),
  decideDamageComparison: (comparisonId, payload) => request(`/enterprise/admin/damage-comparisons/${comparisonId}/decision`, { method: 'PATCH', body: payload }),
  documentOcr: () => request('/enterprise/admin/document-ocr'),
  runDocumentOcr: (documentId, payload = {}) => request(`/enterprise/admin/documents/${documentId}/ocr`, { method: 'POST', body: payload }),
  keyHandovers: () => request('/enterprise/admin/key-handovers'),
  updateKeyHandover: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/key-handover`, { method: 'PATCH', body: payload }),
  cleanlinessScores: () => request('/enterprise/admin/cleanliness-scores'),
  createCleanlinessScore: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/cleanliness-score`, { method: 'POST', body: payload }),
  vehiclePolicies: () => request('/enterprise/owner/vehicle-policies'),
  updateVehiclePolicy: (carId, payload) => request(`/enterprise/owner/vehicles/${carId}/policy`, { method: 'PUT', body: payload }),
  policyViolations: () => request('/enterprise/policy-violations'),
  createPolicyViolation: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/policy-violations`, { method: 'POST', body: payload }),
  trafficFines: () => request('/enterprise/traffic-fines'),
  createTrafficFine: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/traffic-fines`, { method: 'POST', body: payload }),
  tollFees: () => request('/enterprise/toll-fees'),
  createTollFee: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/toll-fees`, { method: 'POST', body: payload }),
  accidentReports: () => request('/enterprise/accident-reports'),
  createAccidentReport: (bookingId, payload) => request(`/enterprise/bookings/${bookingId}/accident-report`, { method: 'POST', body: payload }),
  vehicleImmobilizations: () => request('/enterprise/admin/immobilizations'),
  createVehicleImmobilization: (carId, payload) => request(`/enterprise/admin/vehicles/${carId}/immobilization`, { method: 'POST', body: payload }),
  fraudRules: () => request('/enterprise/admin/fraud-rules'),
  createFraudRule: (payload) => request('/enterprise/admin/fraud-rules', { method: 'POST', body: payload }),
  evaluateFraudRules: (payload) => request('/enterprise/admin/fraud-rules/evaluate', { method: 'POST', body: payload }),
  adminNotes: (params = {}) => request(`/enterprise/admin/notes${toQuery(params)}`),
  createAdminNote: (payload) => request('/enterprise/admin/notes', { method: 'POST', body: payload }),
  userReports: () => request('/enterprise/admin/user-reports'),
  createUserReport: (payload) => request('/enterprise/user-reports', { method: 'POST', body: payload }),
  safetyChecklists: () => request('/enterprise/admin/safety-checklists'),
  updateSafetyChecklist: (carId, payload) => request(`/enterprise/owner/vehicles/${carId}/safety-checklist`, { method: 'PUT', body: payload }),
  bookingRiskAssessments: () => request('/enterprise/admin/booking-risk-assessments'),
  ownerEducation: () => request('/enterprise/education/owner', { auth: false }),
  renterEducation: () => request('/enterprise/education/renter', { auth: false }),
  createEducationArticle: (payload) => request('/enterprise/admin/education', { method: 'POST', body: payload }),
  announcements: () => request('/enterprise/announcements'),
  adminAnnouncements: () => request('/enterprise/admin/announcements'),
  createAnnouncement: (payload) => request('/enterprise/admin/announcements', { method: 'POST', body: payload }),
  commissionExperiments: () => request('/enterprise/admin/commission-experiments'),
  createCommissionExperiment: (payload) => request('/enterprise/admin/commission-experiments', { method: 'POST', body: payload }),
  vehicleImportJobs: () => request('/enterprise/owner/import-jobs'),
  createVehicleImportJob: (payload) => request('/enterprise/owner/import-jobs', { method: 'POST', body: payload }),
  databaseBackups: () => request('/enterprise/admin/backups'),
  createDatabaseBackup: (scheduled = false) => request(`/enterprise/admin/backups${toQuery({ scheduled })}`, { method: 'POST' }),
  restoreDatabaseBackup: (backupId) => request(`/enterprise/admin/backups/${backupId}/restore`, { method: 'PATCH' }),
  supportTickets: () => request('/enterprise/support/tickets'),
  createSupportTicket: (payload) => request('/enterprise/support/tickets', { method: 'POST', body: payload }),
};

export const formatMoney = (cents, currency = 'MAD') =>
  new Intl.NumberFormat(undefined, { style: 'currency', currency }).format((cents || 0) / 100);
