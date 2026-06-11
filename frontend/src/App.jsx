import { Activity, BadgeDollarSign, RadioTower, ShieldCheck } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from './api/client.js';
import heroImage from './assets/ai-mobility-hero.png';
import { AdminConsole } from './components/AdminConsole.jsx';
import { AuthPage } from './components/AuthPage.jsx';
import { BookingPanel } from './components/BookingPanel.jsx';
import { BookingsPanel } from './components/BookingsPanel.jsx';
import { CarCard } from './components/CarCard.jsx';
import { IntelligenceConsole } from './components/IntelligenceConsole.jsx';
import { MarketplaceDepth } from './components/MarketplaceDepth.jsx';
import { NavBar } from './components/NavBar.jsx';
import { OwnerConsole } from './components/OwnerConsole.jsx';
import { OperationsConsole } from './components/OperationsConsole.jsx';
import { ProfilePanel } from './components/ProfilePanel.jsx';
import { PublicIndex } from './components/PublicIndex.jsx';
import { SearchPanel } from './components/SearchPanel.jsx';
import { useAuth } from './context/AuthContext.jsx';
import { demoCars, demoCities, demoOwners, demoReviews } from './data/demoCars.js';

const iso = (daysFromNow) => {
  const date = new Date();
  date.setDate(date.getDate() + daysFromNow);
  return date.toISOString().slice(0, 10);
};

const initialFilters = {
  location: '',
  available_from: iso(1),
  available_to: iso(4),
  electric: false,
  max_price: '',
};

function roleHome(role) {
  if (role === 'owner') return 'owner';
  if (role === 'admin' || role === 'super_admin') return 'admin';
  return 'renter';
}

export default function App() {
  const { ready, user, logout, updateProfile } = useAuth();
  const [activeView, setActiveView] = useState('index');
  const [authRequest, setAuthRequest] = useState({ role: 'renter', mode: 'login' });
  const [filters, setFilters] = useState(initialFilters);
  const [cars, setCars] = useState([]);
  const [selectedCar, setSelectedCar] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [ownerCars, setOwnerCars] = useState([]);
  const [certification, setCertification] = useState(null);
  const [loading, setLoading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');
  const [demoMode, setDemoMode] = useState(false);
  const [dashboard, setDashboard] = useState(null);
  const [adminAnalytics, setAdminAnalytics] = useState(null);
  const [adminUsers, setAdminUsers] = useState([]);
  const [fraudSignals, setFraudSignals] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [coupons, setCoupons] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [wallet, setWallet] = useState(null);
  const [tickets, setTickets] = useState([]);
  const [kycCases, setKycCases] = useState([]);
  const [ownerAnalytics, setOwnerAnalytics] = useState(null);
  const [insuranceProducts, setInsuranceProducts] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [deposits, setDeposits] = useState([]);
  const [damageClaims, setDamageClaims] = useState([]);
  const [ownerAdvanced, setOwnerAdvanced] = useState(null);
  const [maintenanceRecords, setMaintenanceRecords] = useState([]);
  const [ownerVerification, setOwnerVerification] = useState(null);
  const [favorites, setFavorites] = useState([]);
  const [savedSearches, setSavedSearches] = useState([]);
  const [comparison, setComparison] = useState([]);
  const [localization, setLocalization] = useState(null);
  const [moderationQueue, setModerationQueue] = useState([]);
  const [financialControl, setFinancialControl] = useState(null);
  const [securityEvents, setSecurityEvents] = useState([]);
  const [impersonationSessions, setImpersonationSessions] = useState([]);
  const [blacklistEntries, setBlacklistEntries] = useState([]);
  const [noShowRecords, setNoShowRecords] = useState([]);
  const [ownerExtras, setOwnerExtras] = useState([]);
  const [businessAccounts, setBusinessAccounts] = useState([]);
  const [longTermRentals, setLongTermRentals] = useState([]);
  const [demandSignals, setDemandSignals] = useState([]);
  const [pricingRecommendations, setPricingRecommendations] = useState([]);
  const [availabilityConflicts, setAvailabilityConflicts] = useState([]);
  const [activityHeatmap, setActivityHeatmap] = useState(null);
  const [ownerQuality, setOwnerQuality] = useState(null);
  const [renterTrust, setRenterTrust] = useState(null);
  const [searchAlerts, setSearchAlerts] = useState([]);
  const [rankedCars, setRankedCars] = useState([]);
  const [reasonCodes, setReasonCodes] = useState([]);
  const [exportReports, setExportReports] = useState([]);
  const [webhooks, setWebhooks] = useState([]);
  const [webhookDeliveries, setWebhookDeliveries] = useState([]);
  const [mobileDevices, setMobileDevices] = useState([]);
  const [deepOps, setDeepOps] = useState({
    lostItems: [],
    ownerPayouts: [],
    featureFlags: [],
    termsAcceptance: [],
    privacyRequests: [],
    privacyPreferences: null,
    platformHealth: null,
    adminSimulations: [],
    seoPages: [],
    eligibilityRules: [],
  });
  const [safetyOps, setSafetyOps] = useState({
    damageComparisons: [],
    documentOcr: [],
    keyHandovers: [],
    cleanlinessScores: [],
    vehiclePolicies: [],
    policyViolations: [],
    trafficFines: [],
    tollFees: [],
    accidentReports: [],
    vehicleImmobilizations: [],
    fraudRules: [],
    adminNotes: [],
    userReports: [],
    safetyChecklists: [],
    bookingRiskAssessments: [],
    ownerEducation: [],
    renterEducation: [],
    announcements: [],
    commissionExperiments: [],
    vehicleImportJobs: [],
    databaseBackups: [],
  });

  useEffect(() => {
    loadCars(initialFilters);
    loadPublicOperationsData();
  }, []);

  useEffect(() => {
    if (user) {
      if (activeView === 'index' || activeView === 'auth' || activeView === 'renter') {
        setActiveView(roleHome(user.role));
      }
      loadPrivateData(user);
      loadEnterpriseData(user);
    }
  }, [user?.id, user?.role]);

  useEffect(() => {
    if (selectedCar) loadReviews(selectedCar.id);
  }, [selectedCar?.id]);

  async function loadCars(nextFilters = filters) {
    setLoading(true);
    setNotice('');
    try {
      const apiFilters = { ...nextFilters, max_price_cents: nextFilters.max_price ? Math.round(Number(nextFilters.max_price) * 100) : '' };
      delete apiFilters.max_price;
      const results = await api.cars(apiFilters);
      setCars(results);
      setDemoMode(false);
      setSelectedCar((current) => results.find((car) => car.id === current?.id) || results[0] || null);
    } catch (err) {
      const filtered = demoCars.filter((car) => {
        const haystack = `${car.location_city} ${car.location_country} ${car.pickup_address} ${car.make} ${car.model} ${car.category} ${car.owner_name}`.toLowerCase();
        const matchesSearch = !nextFilters.location || haystack.includes(nextFilters.location.toLowerCase());
        const matchesElectric = !nextFilters.electric || car.electric;
        const matchesPrice = !nextFilters.max_price || car.daily_rate_cents <= Math.round(Number(nextFilters.max_price) * 100);
        return matchesSearch && matchesElectric && matchesPrice;
      });
      setCars(filtered.length ? filtered : demoCars);
      setSelectedCar(filtered[0] || demoCars[0]);
      setDemoMode(true);
      setNotice('Backend not reachable, showing demo inventory.');
    } finally {
      setLoading(false);
    }
  }

  async function loadReviews(carId) {
    try {
      setReviews(await api.carReviews(carId));
    } catch {
      setReviews(demoReviews.filter((review) => review.car_id === carId));
    }
  }

  async function loadPublicOperationsData() {
    try { setInsuranceProducts(await api.insuranceProducts()); } catch { setInsuranceProducts([]); }
    try { setLocalization(await api.localizationBundle()); } catch { setLocalization(null); }
    try { setRankedCars(await api.rankedCars()); } catch { setRankedCars([]); }
    try {
      const pages = await api.seoPages();
      setDeepOps((current) => ({ ...current, seoPages: pages }));
    } catch {
      setDeepOps((current) => ({ ...current, seoPages: [] }));
    }
  }

  async function loadPrivateData(currentUser = user) {
    if (!currentUser) return;
    try { setBookings(await api.bookings()); } catch { setBookings([]); }
    if (currentUser.role === 'owner') {
      try { setCertification(await api.myCertification()); } catch { setCertification(null); }
      try { setOwnerCars(await api.myCars()); } catch { setOwnerCars([]); }
    }
  }

  async function loadEnterpriseData(currentUser = user) {
    if (!currentUser) return;
    try { setRecommendations(await api.aiRecommendations()); } catch { setRecommendations([]); }
    try { setWallet(await api.wallet()); } catch { setWallet(null); }
    try { setTickets(await api.supportTickets()); } catch { setTickets([]); }
    try { setKycCases(await api.myKyc()); } catch { setKycCases([]); }
    try { setNotifications(await api.notifications()); } catch { setNotifications([]); }
    try { setDeposits(await api.deposits()); } catch { setDeposits([]); }
    try { setDamageClaims(await api.damageClaims()); } catch { setDamageClaims([]); }
    try { setInsuranceProducts(await api.insuranceProducts()); } catch { setInsuranceProducts([]); }
    try { setLocalization(await api.localizationBundle()); } catch { setLocalization(null); }
    try { setNoShowRecords(await api.noShowRecords()); } catch { setNoShowRecords([]); }
    try { setBusinessAccounts(await api.businessAccounts()); } catch { setBusinessAccounts([]); }
    try { setLongTermRentals(await api.longTermRentals()); } catch { setLongTermRentals([]); }
    try { setMobileDevices(await api.mobileDevices()); } catch { setMobileDevices([]); }
    try { setRankedCars(await api.rankedCars()); } catch { setRankedCars([]); }
    const nextDeepOps = { lostItems: [], ownerPayouts: [], featureFlags: [], termsAcceptance: [], privacyRequests: [], privacyPreferences: null, platformHealth: null, adminSimulations: [], seoPages: [], eligibilityRules: [] };
    const nextSafetyOps = {
      damageComparisons: [],
      documentOcr: [],
      keyHandovers: [],
      cleanlinessScores: [],
      vehiclePolicies: [],
      policyViolations: [],
      trafficFines: [],
      tollFees: [],
      accidentReports: [],
      vehicleImmobilizations: [],
      fraudRules: [],
      adminNotes: [],
      userReports: [],
      safetyChecklists: [],
      bookingRiskAssessments: [],
      ownerEducation: [],
      renterEducation: [],
      announcements: [],
      commissionExperiments: [],
      vehicleImportJobs: [],
      databaseBackups: [],
    };
    try { nextDeepOps.lostItems = await api.lostItems(); } catch { nextDeepOps.lostItems = []; }
    try { nextDeepOps.ownerPayouts = await api.ownerPayouts(); } catch { nextDeepOps.ownerPayouts = []; }
    try { nextDeepOps.termsAcceptance = await api.termsAcceptance(); } catch { nextDeepOps.termsAcceptance = []; }
    try { nextDeepOps.privacyRequests = await api.privacyRequests(); } catch { nextDeepOps.privacyRequests = []; }
    try { nextDeepOps.privacyPreferences = await api.privacyPreferences(); } catch { nextDeepOps.privacyPreferences = null; }
    try { nextDeepOps.seoPages = await api.seoPages(); } catch { nextDeepOps.seoPages = []; }
    try { nextSafetyOps.damageComparisons = await api.damageComparisons(); } catch { nextSafetyOps.damageComparisons = []; }
    try { nextSafetyOps.keyHandovers = await api.keyHandovers(); } catch { nextSafetyOps.keyHandovers = []; }
    try { nextSafetyOps.cleanlinessScores = await api.cleanlinessScores(); } catch { nextSafetyOps.cleanlinessScores = []; }
    try { nextSafetyOps.vehiclePolicies = await api.vehiclePolicies(); } catch { nextSafetyOps.vehiclePolicies = []; }
    try { nextSafetyOps.policyViolations = await api.policyViolations(); } catch { nextSafetyOps.policyViolations = []; }
    try { nextSafetyOps.trafficFines = await api.trafficFines(); } catch { nextSafetyOps.trafficFines = []; }
    try { nextSafetyOps.tollFees = await api.tollFees(); } catch { nextSafetyOps.tollFees = []; }
    try { nextSafetyOps.accidentReports = await api.accidentReports(); } catch { nextSafetyOps.accidentReports = []; }
    try { nextSafetyOps.ownerEducation = await api.ownerEducation(); } catch { nextSafetyOps.ownerEducation = []; }
    try { nextSafetyOps.renterEducation = await api.renterEducation(); } catch { nextSafetyOps.renterEducation = []; }
    try { nextSafetyOps.announcements = await api.announcements(); } catch { nextSafetyOps.announcements = []; }
    try { nextSafetyOps.vehicleImportJobs = await api.vehicleImportJobs(); } catch { nextSafetyOps.vehicleImportJobs = []; }
    if (currentUser.role === 'renter') {
      try { setFavorites(await api.favoriteCars()); } catch { setFavorites([]); }
      try { setSavedSearches(await api.savedSearches()); } catch { setSavedSearches([]); }
      try { setSearchAlerts(await api.searchAlerts()); } catch { setSearchAlerts([]); }
      try { setRenterTrust(await api.renterTrustBadge()); } catch { setRenterTrust(null); }
    }
    if (currentUser.role === 'owner') {
      try { setOwnerAnalytics(await api.ownerAnalytics()); } catch { setOwnerAnalytics(null); }
      try { setOwnerAdvanced(await api.ownerAdvancedAnalytics()); } catch { setOwnerAdvanced(null); }
      try { setMaintenanceRecords(await api.ownerMaintenance()); } catch { setMaintenanceRecords([]); }
      try { setOwnerVerification(await api.ownerVerificationProfile()); } catch { setOwnerVerification(null); }
      try { setOwnerExtras(await api.ownerExtras()); } catch { setOwnerExtras([]); }
      try { setDemandSignals(await api.demandCalendar()); } catch { setDemandSignals([]); }
      try { setPricingRecommendations(await api.pricingRecommendations()); } catch { setPricingRecommendations([]); }
      try { setOwnerQuality(await api.ownerQualityMetrics()); } catch { setOwnerQuality(null); }
    }
    if (['admin', 'super_admin'].includes(currentUser.role)) {
      try { setDashboard(await api.adminDashboard()); } catch { setDashboard(null); }
      try { setAdminAnalytics(await api.adminAnalytics()); } catch { setAdminAnalytics(null); }
      try { setAdminUsers(await api.adminUsers()); } catch { setAdminUsers([]); }
      try { setFraudSignals(await api.fraudSignals()); } catch { setFraudSignals([]); }
      try { setAuditLogs(await api.auditLogs()); } catch { setAuditLogs([]); }
      try { setCoupons(await api.coupons()); } catch { setCoupons([]); }
      try { setModerationQueue(await api.moderationQueue()); } catch { setModerationQueue([]); }
      try { setFinancialControl(await api.financialControl()); } catch { setFinancialControl(null); }
      try { setSecurityEvents(await api.securityEvents()); } catch { setSecurityEvents([]); }
      try { setImpersonationSessions(await api.impersonationSessions()); } catch { setImpersonationSessions([]); }
      try { setBlacklistEntries(await api.blacklistEntries()); } catch { setBlacklistEntries([]); }
      try { setOwnerExtras(await api.ownerExtras()); } catch { setOwnerExtras([]); }
      try { setDemandSignals(await api.demandCalendar()); } catch { setDemandSignals([]); }
      try { setPricingRecommendations(await api.pricingRecommendations()); } catch { setPricingRecommendations([]); }
      try { setAvailabilityConflicts(await api.availabilityConflicts()); } catch { setAvailabilityConflicts([]); }
      try { setActivityHeatmap(await api.activityHeatmap()); } catch { setActivityHeatmap(null); }
      try { setReasonCodes(await api.reasonCodes()); } catch { setReasonCodes([]); }
      try { setExportReports(await api.exportReports()); } catch { setExportReports([]); }
      try { setWebhooks(await api.webhooks()); } catch { setWebhooks([]); }
      try { setWebhookDeliveries(await api.webhookDeliveries()); } catch { setWebhookDeliveries([]); }
      try { nextDeepOps.featureFlags = await api.featureFlags(); } catch { nextDeepOps.featureFlags = []; }
      try { nextDeepOps.platformHealth = await api.platformHealth(); } catch { nextDeepOps.platformHealth = null; }
      try { nextDeepOps.adminSimulations = await api.adminSimulations(); } catch { nextDeepOps.adminSimulations = []; }
      try { nextDeepOps.eligibilityRules = await api.eligibilityRules(); } catch { nextDeepOps.eligibilityRules = []; }
      try { nextSafetyOps.documentOcr = await api.documentOcr(); } catch { nextSafetyOps.documentOcr = []; }
      try { nextSafetyOps.vehicleImmobilizations = await api.vehicleImmobilizations(); } catch { nextSafetyOps.vehicleImmobilizations = []; }
      try { nextSafetyOps.fraudRules = await api.fraudRules(); } catch { nextSafetyOps.fraudRules = []; }
      try { nextSafetyOps.adminNotes = await api.adminNotes(); } catch { nextSafetyOps.adminNotes = []; }
      try { nextSafetyOps.userReports = await api.userReports(); } catch { nextSafetyOps.userReports = []; }
      try { nextSafetyOps.safetyChecklists = await api.safetyChecklists(); } catch { nextSafetyOps.safetyChecklists = []; }
      try { nextSafetyOps.bookingRiskAssessments = await api.bookingRiskAssessments(); } catch { nextSafetyOps.bookingRiskAssessments = []; }
      try { nextSafetyOps.commissionExperiments = await api.commissionExperiments(); } catch { nextSafetyOps.commissionExperiments = []; }
      try { nextSafetyOps.databaseBackups = await api.databaseBackups(); } catch { nextSafetyOps.databaseBackups = []; }
    }
    setDeepOps(nextDeepOps);
    setSafetyOps(nextSafetyOps);
  }

  function openAuth(role = 'renter', mode = 'login') {
    setAuthRequest({ role, mode });
    setActiveView('auth');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function afterAuth(nextUser) {
    setActiveView(roleHome(nextUser.role));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  async function withBusy(action) {
    setBusy(true);
    setNotice('');
    try { await action(); } catch (err) { setNotice(err.message); } finally { setBusy(false); }
  }

  async function handleBook(car, dates) {
    if (!user) {
      setNotice('Sign in as a renter to reserve a car.');
      openAuth('renter', 'login');
      return;
    }
    if (user.role !== 'renter') {
      setNotice('Owner and admin accounts cannot create renter reservations.');
      return;
    }
    await withBusy(async () => {
      const booking = await api.createBooking({ car_id: car.id, ...dates });
      const payment = await api.checkout({ booking_id: booking.id });
      await loadPrivateData(user);
      await loadCars(filters);
      setNotice(payment.provider === 'development_mock' ? 'Development payment confirmed and booking secured.' : 'Stripe payment intent created.');
    });
  }

  async function handlePay(booking) {
    await withBusy(async () => {
      const payment = await api.checkout({ booking_id: booking.id });
      await loadPrivateData(user);
      setNotice(payment.provider === 'development_mock' ? 'Development payment confirmed.' : 'Stripe payment intent created.');
    });
  }

  async function handleCertification(formData) {
    await withBusy(async () => {
      setCertification(await api.submitCertification(formData));
      setNotice('Certification submitted for verification.');
    });
  }

  async function handleCreateCar(payload) {
    await withBusy(async () => {
      await api.createCar(payload);
      await loadPrivateData(user);
      await loadCars(filters);
      setNotice('Fleet vehicle published.');
    });
  }

  async function handleReview(payload) {
    await withBusy(async () => {
      await api.createReview(payload);
      await loadReviews(selectedCar.id);
      await loadCars(filters);
      setNotice('Review posted.');
    });
  }

  async function handleProfileSave(payload) {
    await withBusy(async () => {
      await updateProfile(payload);
      setNotice('Profile updated.');
    });
  }

  async function handleCreateCoupon(payload) {
    await withBusy(async () => {
      await api.createCoupon(payload);
      await loadEnterpriseData(user);
      setNotice('Coupon created.');
    });
  }

  async function handleCreateTicket(payload) {
    await withBusy(async () => {
      await api.createSupportTicket(payload);
      await loadEnterpriseData(user);
      setNotice('Support ticket created.');
    });
  }

  async function handleSubmitKyc() {
    await withBusy(async () => {
      await api.submitKyc({ provider: 'manual_review', notes: 'Submitted from web command center' });
      await loadEnterpriseData(user);
      setNotice('KYC case submitted.');
    });
  }

  async function handleTripAction(action, booking, payload = null) {
    await withBusy(async () => {
      if (action === 'ownerReady') await api.ownerReady(booking.id);
      if (action === 'pickupStart') await api.pickupStart(booking.id);
      if (action === 'pickupInspection') await api.pickupInspection(booking.id, payload);
      if (action === 'returnStart') await api.returnStart(booking.id);
      if (action === 'returnInspection') await api.returnInspection(booking.id, payload);
      if (action === 'contract') {
        const contract = await api.bookingContract(booking.id);
        setNotice(`Contract generated: ${contract.pdf_url}`);
      } else {
        setNotice('Trip workflow updated.');
      }
      await loadPrivateData(user);
      await loadEnterpriseData(user);
    });
  }

  async function handleFavorite(car) {
    await withBusy(async () => {
      await api.saveFavoriteCar(car.id);
      await loadEnterpriseData(user);
      setNotice('Car saved to favorites.');
    });
  }

  async function handleCompare(car) {
    await withBusy(async () => {
      const ids = Array.from(new Set([...comparison.map((item) => item.car.id), car.id])).slice(-4);
      setComparison(await api.compareCars(ids));
      setNotice('Comparison updated.');
    });
  }

  async function handleCreateMaintenance(payload) {
    await withBusy(async () => {
      await api.createMaintenance(payload);
      await loadPrivateData(user);
      await loadEnterpriseData(user);
      setNotice('Maintenance record saved.');
    });
  }

  async function handleCreateDamageClaim(payload) {
    await withBusy(async () => {
      await api.createDamageClaim(payload);
      await loadEnterpriseData(user);
      setNotice('Damage claim opened for admin review.');
    });
  }

  async function handleCreateSavedSearch(payload) {
    await withBusy(async () => {
      await api.createSavedSearch(payload);
      await loadEnterpriseData(user);
      setNotice('Saved search created.');
    });
  }

  async function handleCreateSearchAlert(payload) {
    await withBusy(async () => {
      await api.createSearchAlert(payload);
      await loadEnterpriseData(user);
      setNotice('Search alert created.');
    });
  }

  async function handleCreateExtraService(payload) {
    await withBusy(async () => {
      await api.createExtraService(payload);
      await loadEnterpriseData(user);
      setNotice('Extra service added.');
    });
  }

  async function handleGeneratePricingRecommendations() {
    await withBusy(async () => {
      await api.generatePricingRecommendations();
      await loadEnterpriseData(user);
      setNotice('Pricing recommendations generated.');
    });
  }

  async function handleCreateBusinessAccount(payload) {
    await withBusy(async () => {
      await api.createBusinessAccount(payload);
      await loadEnterpriseData(user);
      setNotice('Business account submitted.');
    });
  }

  async function handleCreateLongTermRental(payload) {
    await withBusy(async () => {
      await api.createLongTermRental(payload);
      await loadEnterpriseData(user);
      setNotice('Long-term rental request created.');
    });
  }

  async function handleCreateBlacklistEntry(payload) {
    await withBusy(async () => {
      await api.createBlacklistEntry(payload);
      await loadEnterpriseData(user);
      setNotice('Blacklist entry saved.');
    });
  }

  async function handleCreateExportReport(payload) {
    await withBusy(async () => {
      await api.createExportReport(payload);
      await loadEnterpriseData(user);
      setNotice('Export report generated.');
    });
  }

  async function handleCreateWebhook(payload) {
    await withBusy(async () => {
      await api.createWebhook(payload);
      await loadEnterpriseData(user);
      setNotice('Webhook endpoint saved.');
    });
  }

  async function handleTestWebhook(endpointId) {
    await withBusy(async () => {
      await api.testWebhook(endpointId);
      await loadEnterpriseData(user);
      setNotice('Webhook test delivery queued.');
    });
  }

  async function handleRegisterMobileDevice(payload) {
    await withBusy(async () => {
      await api.registerMobileDevice(payload);
      await api.createMobileSession({ app_version: payload.app_version || '1.0.0', api_version: 'v1' });
      await loadEnterpriseData(user);
      setNotice('Mobile device registered for push/API v1.');
    });
  }

  async function handleScanAvailabilityConflicts() {
    await withBusy(async () => {
      await api.scanAvailabilityConflicts();
      await loadEnterpriseData(user);
      setNotice('Availability conflicts scanned.');
    });
  }

  async function handleStartImpersonation(payload) {
    await withBusy(async () => {
      const session = await api.startImpersonation(payload);
      await loadEnterpriseData(user);
      setNotice(`Read-only impersonation token created for session #${session.id}.`);
    });
  }

  async function handleCreateDemandSignal(payload) {
    await withBusy(async () => {
      await api.createDemandSignal(payload);
      await loadEnterpriseData(user);
      setNotice('Demand signal added to the seasonal calendar.');
    });
  }

  function handleCitySelect(city) {
    const nextFilters = { ...filters, location: city };
    setFilters(nextFilters);
    loadCars(nextFilters);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function signedOut() {
    logout();
    setActiveView('index');
    setBookings([]);
    setOwnerCars([]);
    setCertification(null);
    setDashboard(null);
    setAdminUsers([]);
    setRecommendations([]);
    setTickets([]);
    setWallet(null);
    setNotifications([]);
    setDeposits([]);
    setDamageClaims([]);
    setOwnerAdvanced(null);
    setMaintenanceRecords([]);
    setOwnerVerification(null);
    setFavorites([]);
    setSavedSearches([]);
    setComparison([]);
    setModerationQueue([]);
    setFinancialControl(null);
    setSecurityEvents([]);
    setImpersonationSessions([]);
    setBlacklistEntries([]);
    setNoShowRecords([]);
    setOwnerExtras([]);
    setBusinessAccounts([]);
    setLongTermRentals([]);
    setDemandSignals([]);
    setPricingRecommendations([]);
    setAvailabilityConflicts([]);
    setActivityHeatmap(null);
    setOwnerQuality(null);
    setRenterTrust(null);
    setSearchAlerts([]);
    setRankedCars([]);
    setReasonCodes([]);
    setExportReports([]);
    setWebhooks([]);
    setWebhookDeliveries([]);
    setMobileDevices([]);
    setDeepOps({ lostItems: [], ownerPayouts: [], featureFlags: [], termsAcceptance: [], privacyRequests: [], privacyPreferences: null, platformHealth: null, adminSimulations: [], seoPages: [], eligibilityRules: [] });
  }

  if (!ready) {
    return <div className="app-shell loading-shell"><span className="eyebrow">Loading NeuroDrive</span></div>;
  }

  if (!user && activeView === 'auth') {
    return <AuthPage requestedRole={authRequest.role} initialMode={authRequest.mode} onBack={() => setActiveView('index')} onDone={afterAuth} />;
  }

  if (!user) {
    return <PublicIndex cars={cars.length ? cars : demoCars} cities={demoCities} owners={demoOwners} onAuth={openAuth} />;
  }

  return (
    <div className="app-shell">
      <NavBar activeView={activeView} setActiveView={setActiveView} user={user} onAuth={() => openAuth('renter', 'login')} onLogout={signedOut} />

      {activeView === 'renter' && (
        <section className="hero-shell renter-hero">
          <img className="hero-image" src={heroImage} alt="Futuristic electric car at an AI mobility hub" />
          <div className="hero-content">
            <span className="eyebrow"><RadioTower size={16} /> Renter marketplace</span>
            <h1>Browse cars</h1>
            <p>Search by city, owner, make, model, category, availability, EV preference, or budget.</p>
            <SearchPanel filters={filters} onChange={setFilters} onSearch={loadCars} loading={loading} />
          </div>
          <div className="hero-metrics" aria-label="Marketplace metrics">
            <span><Activity size={17} /><strong>{cars.length || demoCars.length}</strong> live matches</span>
            <span><ShieldCheck size={17} /><strong>verified</strong> owners</span>
            <span><BadgeDollarSign size={17} /><strong>{demoMode ? 'demo' : 'api'}</strong> source</span>
          </div>
        </section>
      )}

      <main className="main-surface role-main">
        {notice && <div className="notice-bar" role="status">{notice}</div>}

        {activeView === 'renter' && (
          <section className="market-layout renter-page-layout">
            <div className="results-column">
              <div className="section-head">
                <div>
                  <span className="eyebrow">Rental page</span>
                  <h2>Available fleet</h2>
                </div>
                <span className="count-pill">{cars.length} cars</span>
              </div>
              <div className="car-grid">
                {cars.map((car) => <CarCard key={car.id} car={car} active={selectedCar?.id === car.id} onSelect={setSelectedCar} />)}
              </div>
            </div>
            <BookingPanel car={selectedCar} user={user} filters={filters} bookings={bookings} reviews={reviews} insuranceProducts={insuranceProducts} busy={busy} onBook={handleBook} onReview={handleReview} onFavorite={handleFavorite} onCompare={handleCompare} onClose={() => setSelectedCar(null)} />
            <MarketplaceDepth cars={cars.length ? cars : demoCars} cities={demoCities} owners={demoOwners} onCitySelect={handleCitySelect} />
          </section>
        )}

        {activeView === 'owner' && user.role === 'owner' && (
          <section className="role-page-stack">
            <div className="role-page-head">
              <span className="eyebrow">Owner page</span>
              <h1>Fleet, certification, and revenue tools</h1>
            </div>
            <OwnerConsole certification={certification} cars={ownerCars} onCertification={handleCertification} onCreateCar={handleCreateCar} busy={busy} />
            <IntelligenceConsole recommendations={recommendations} wallet={wallet} tickets={tickets} ownerAnalytics={ownerAnalytics} kycCases={kycCases} busy={busy} user={user} onCreateTicket={handleCreateTicket} onSubmitKyc={handleSubmitKyc} />
            <OperationsConsole
              user={user}
              notifications={notifications}
              deposits={deposits}
              damageClaims={damageClaims}
              ownerAdvanced={ownerAdvanced}
              maintenanceRecords={maintenanceRecords}
              ownerVerification={ownerVerification}
              favorites={favorites}
              savedSearches={savedSearches}
              comparison={comparison}
              localization={localization}
              moderationQueue={moderationQueue}
              financialControl={financialControl}
              securityEvents={securityEvents}
              impersonationSessions={impersonationSessions}
              blacklistEntries={blacklistEntries}
              noShowRecords={noShowRecords}
              ownerExtras={ownerExtras}
              businessAccounts={businessAccounts}
              longTermRentals={longTermRentals}
              demandSignals={demandSignals}
              pricingRecommendations={pricingRecommendations}
              availabilityConflicts={availabilityConflicts}
              activityHeatmap={activityHeatmap}
              ownerQuality={ownerQuality}
              renterTrust={renterTrust}
              searchAlerts={searchAlerts}
              rankedCars={rankedCars}
              reasonCodes={reasonCodes}
              exportReports={exportReports}
              webhooks={webhooks}
              webhookDeliveries={webhookDeliveries}
              mobileDevices={mobileDevices}
              deepOps={deepOps}
              safetyOps={safetyOps}
              ownerCars={ownerCars}
              cars={cars}
              busy={busy}
              onCreateMaintenance={handleCreateMaintenance}
              onCreateDamageClaim={handleCreateDamageClaim}
              onCreateSavedSearch={handleCreateSavedSearch}
              onCreateSearchAlert={handleCreateSearchAlert}
              onCreateExtraService={handleCreateExtraService}
              onGeneratePricingRecommendations={handleGeneratePricingRecommendations}
              onCreateBusinessAccount={handleCreateBusinessAccount}
              onCreateLongTermRental={handleCreateLongTermRental}
              onCreateBlacklistEntry={handleCreateBlacklistEntry}
              onCreateExportReport={handleCreateExportReport}
              onCreateWebhook={handleCreateWebhook}
              onTestWebhook={handleTestWebhook}
              onRegisterMobileDevice={handleRegisterMobileDevice}
              onScanAvailabilityConflicts={handleScanAvailabilityConflicts}
              onStartImpersonation={handleStartImpersonation}
              onCreateDemandSignal={handleCreateDemandSignal}
            />
          </section>
        )}

        {activeView === 'admin' && ['admin', 'super_admin'].includes(user.role) && (
          <section className="role-page-stack">
            <div className="role-page-head">
              <span className="eyebrow">Admin page</span>
              <h1>Platform operations and controls</h1>
            </div>
            <AdminConsole dashboard={dashboard} analytics={adminAnalytics} users={adminUsers} fraud={fraudSignals} coupons={coupons} auditLogs={auditLogs} busy={busy} onRefresh={() => loadEnterpriseData(user)} onCreateCoupon={handleCreateCoupon} />
            <OperationsConsole
              user={user}
              notifications={notifications}
              deposits={deposits}
              damageClaims={damageClaims}
              ownerAdvanced={ownerAdvanced}
              maintenanceRecords={maintenanceRecords}
              ownerVerification={ownerVerification}
              favorites={favorites}
              savedSearches={savedSearches}
              comparison={comparison}
              localization={localization}
              moderationQueue={moderationQueue}
              financialControl={financialControl}
              securityEvents={securityEvents}
              impersonationSessions={impersonationSessions}
              blacklistEntries={blacklistEntries}
              noShowRecords={noShowRecords}
              ownerExtras={ownerExtras}
              businessAccounts={businessAccounts}
              longTermRentals={longTermRentals}
              demandSignals={demandSignals}
              pricingRecommendations={pricingRecommendations}
              availabilityConflicts={availabilityConflicts}
              activityHeatmap={activityHeatmap}
              ownerQuality={ownerQuality}
              renterTrust={renterTrust}
              searchAlerts={searchAlerts}
              rankedCars={rankedCars}
              reasonCodes={reasonCodes}
              exportReports={exportReports}
              webhooks={webhooks}
              webhookDeliveries={webhookDeliveries}
              mobileDevices={mobileDevices}
              deepOps={deepOps}
              safetyOps={safetyOps}
              ownerCars={ownerCars}
              cars={cars}
              busy={busy}
              onCreateMaintenance={handleCreateMaintenance}
              onCreateDamageClaim={handleCreateDamageClaim}
              onCreateSavedSearch={handleCreateSavedSearch}
              onCreateSearchAlert={handleCreateSearchAlert}
              onCreateExtraService={handleCreateExtraService}
              onGeneratePricingRecommendations={handleGeneratePricingRecommendations}
              onCreateBusinessAccount={handleCreateBusinessAccount}
              onCreateLongTermRental={handleCreateLongTermRental}
              onCreateBlacklistEntry={handleCreateBlacklistEntry}
              onCreateExportReport={handleCreateExportReport}
              onCreateWebhook={handleCreateWebhook}
              onTestWebhook={handleTestWebhook}
              onRegisterMobileDevice={handleRegisterMobileDevice}
              onScanAvailabilityConflicts={handleScanAvailabilityConflicts}
              onStartImpersonation={handleStartImpersonation}
              onCreateDemandSignal={handleCreateDemandSignal}
            />
          </section>
        )}

        {activeView === 'operations' && (
          <section className="role-page-stack">
            <div className="role-page-head">
              <span className="eyebrow">Operations page</span>
              <h1>Rental operations center</h1>
            </div>
            <OperationsConsole
              user={user}
              notifications={notifications}
              deposits={deposits}
              damageClaims={damageClaims}
              ownerAdvanced={ownerAdvanced}
              maintenanceRecords={maintenanceRecords}
              ownerVerification={ownerVerification}
              favorites={favorites}
              savedSearches={savedSearches}
              comparison={comparison}
              localization={localization}
              moderationQueue={moderationQueue}
              financialControl={financialControl}
              securityEvents={securityEvents}
              impersonationSessions={impersonationSessions}
              blacklistEntries={blacklistEntries}
              noShowRecords={noShowRecords}
              ownerExtras={ownerExtras}
              businessAccounts={businessAccounts}
              longTermRentals={longTermRentals}
              demandSignals={demandSignals}
              pricingRecommendations={pricingRecommendations}
              availabilityConflicts={availabilityConflicts}
              activityHeatmap={activityHeatmap}
              ownerQuality={ownerQuality}
              renterTrust={renterTrust}
              searchAlerts={searchAlerts}
              rankedCars={rankedCars}
              reasonCodes={reasonCodes}
              exportReports={exportReports}
              webhooks={webhooks}
              webhookDeliveries={webhookDeliveries}
              mobileDevices={mobileDevices}
              deepOps={deepOps}
              safetyOps={safetyOps}
              ownerCars={ownerCars}
              cars={cars}
              busy={busy}
              onCreateMaintenance={handleCreateMaintenance}
              onCreateDamageClaim={handleCreateDamageClaim}
              onCreateSavedSearch={handleCreateSavedSearch}
              onCreateSearchAlert={handleCreateSearchAlert}
              onCreateExtraService={handleCreateExtraService}
              onGeneratePricingRecommendations={handleGeneratePricingRecommendations}
              onCreateBusinessAccount={handleCreateBusinessAccount}
              onCreateLongTermRental={handleCreateLongTermRental}
              onCreateBlacklistEntry={handleCreateBlacklistEntry}
              onCreateExportReport={handleCreateExportReport}
              onCreateWebhook={handleCreateWebhook}
              onTestWebhook={handleTestWebhook}
              onRegisterMobileDevice={handleRegisterMobileDevice}
              onScanAvailabilityConflicts={handleScanAvailabilityConflicts}
              onStartImpersonation={handleStartImpersonation}
              onCreateDemandSignal={handleCreateDemandSignal}
            />
          </section>
        )}

        {activeView === 'intelligence' && (
          <IntelligenceConsole recommendations={recommendations} wallet={wallet} tickets={tickets} ownerAnalytics={ownerAnalytics} kycCases={kycCases} busy={busy} user={user} onCreateTicket={handleCreateTicket} onSubmitKyc={handleSubmitKyc} />
        )}

        {activeView === 'bookings' && <BookingsPanel bookings={bookings} user={user} onPay={handlePay} onTripAction={handleTripAction} busy={busy} />}

        {activeView === 'profile' && <ProfilePanel user={user} onSave={handleProfileSave} busy={busy} />}
      </main>
    </div>
  );
}
