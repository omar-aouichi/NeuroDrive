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

  useEffect(() => {
    loadCars(initialFilters);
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
    if (currentUser.role === 'owner') {
      try { setOwnerAnalytics(await api.ownerAnalytics()); } catch { setOwnerAnalytics(null); }
    }
    if (['admin', 'super_admin'].includes(currentUser.role)) {
      try { setDashboard(await api.adminDashboard()); } catch { setDashboard(null); }
      try { setAdminAnalytics(await api.adminAnalytics()); } catch { setAdminAnalytics(null); }
      try { setAdminUsers(await api.adminUsers()); } catch { setAdminUsers([]); }
      try { setFraudSignals(await api.fraudSignals()); } catch { setFraudSignals([]); }
      try { setAuditLogs(await api.auditLogs()); } catch { setAuditLogs([]); }
      try { setCoupons(await api.coupons()); } catch { setCoupons([]); }
    }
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
            <BookingPanel car={selectedCar} user={user} filters={filters} bookings={bookings} reviews={reviews} busy={busy} onBook={handleBook} onReview={handleReview} onClose={() => setSelectedCar(null)} />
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
          </section>
        )}

        {activeView === 'admin' && ['admin', 'super_admin'].includes(user.role) && (
          <section className="role-page-stack">
            <div className="role-page-head">
              <span className="eyebrow">Admin page</span>
              <h1>Platform operations and controls</h1>
            </div>
            <AdminConsole dashboard={dashboard} analytics={adminAnalytics} users={adminUsers} fraud={fraudSignals} coupons={coupons} auditLogs={auditLogs} busy={busy} onRefresh={() => loadEnterpriseData(user)} onCreateCoupon={handleCreateCoupon} />
          </section>
        )}

        {activeView === 'intelligence' && (
          <IntelligenceConsole recommendations={recommendations} wallet={wallet} tickets={tickets} ownerAnalytics={ownerAnalytics} kycCases={kycCases} busy={busy} user={user} onCreateTicket={handleCreateTicket} onSubmitKyc={handleSubmitKyc} />
        )}

        {activeView === 'bookings' && <BookingsPanel bookings={bookings} onPay={handlePay} busy={busy} />}

        {activeView === 'profile' && <ProfilePanel user={user} onSave={handleProfileSave} busy={busy} />}
      </main>
    </div>
  );
}
