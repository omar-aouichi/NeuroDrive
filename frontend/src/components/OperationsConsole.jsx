import {
  AlertTriangle,
  Ban,
  Bell,
  Briefcase,
  Building2,
  CalendarDays,
  ClipboardList,
  Download,
  FileWarning,
  Gauge,
  GitCompare,
  Heart,
  KeyRound,
  Languages,
  LineChart,
  MapPinned,
  Plug,
  RefreshCw,
  ShieldCheck,
  Smartphone,
  Sparkles,
  UserCheck,
  WalletCards,
  Wrench,
} from 'lucide-react';
import { formatMoney } from '../api/client.js';

function Status({ value }) {
  return <span className={`status-pill ${value || 'missing'}`}>{value || 'missing'}</span>;
}

function MiniRows({ items, empty, render }) {
  return <div className="dense-list compact-list">{items?.length ? items.map(render) : <p>{empty}</p>}</div>;
}

function formatDate(value) {
  return value ? new Date(value).toLocaleDateString() : 'No date';
}

function shortJson(value) {
  if (!value) return '';
  const text = JSON.stringify(value);
  return text.length > 54 ? `${text.slice(0, 54)}...` : text;
}

export function OperationsConsole({
  user,
  notifications = [],
  deposits = [],
  damageClaims = [],
  ownerAdvanced,
  maintenanceRecords = [],
  ownerVerification,
  favorites = [],
  savedSearches = [],
  comparison = [],
  localization,
  moderationQueue = [],
  financialControl,
  securityEvents = [],
  impersonationSessions = [],
  blacklistEntries = [],
  noShowRecords = [],
  ownerExtras = [],
  businessAccounts = [],
  longTermRentals = [],
  demandSignals = [],
  pricingRecommendations = [],
  availabilityConflicts = [],
  activityHeatmap,
  ownerQuality,
  renterTrust,
  searchAlerts = [],
  rankedCars = [],
  reasonCodes = [],
  exportReports = [],
  webhooks = [],
  webhookDeliveries = [],
  mobileDevices = [],
  deepOps = {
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
  },
  safetyOps = {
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
  },
  ownerCars = [],
  cars = [],
  busy,
  onCreateMaintenance,
  onCreateDamageClaim,
  onCreateSavedSearch,
  onCreateSearchAlert,
  onCreateExtraService,
  onGeneratePricingRecommendations,
  onCreateBusinessAccount,
  onCreateLongTermRental,
  onCreateBlacklistEntry,
  onCreateExportReport,
  onCreateWebhook,
  onTestWebhook,
  onRegisterMobileDevice,
  onScanAvailabilityConflicts,
  onStartImpersonation,
  onCreateDemandSignal,
}) {
  const isOwner = user?.role === 'owner';
  const isRenter = user?.role === 'renter';
  const isAdmin = ['admin', 'super_admin'].includes(user?.role);
  const carOptions = isOwner ? ownerCars : cars;

  async function submitMaintenance(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateMaintenance({
      car_id: Number(form.get('car_id')),
      maintenance_type: form.get('maintenance_type'),
      status: form.get('status'),
      due_date: form.get('due_date') || null,
      cost_cents: Math.round(Number(form.get('cost') || 0) * 100),
      makes_vehicle_unavailable: form.get('unavailable') === 'on',
      notes: form.get('notes') || null,
    });
    event.currentTarget.reset();
  }

  async function submitDamage(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateDamageClaim({
      booking_id: Number(form.get('booking_id')),
      title: form.get('title'),
      description: form.get('description'),
      proof_urls: String(form.get('proof_urls') || '').split(',').map((item) => item.trim()).filter(Boolean),
      estimated_repair_cents: Math.round(Number(form.get('estimated_repair') || 0) * 100),
    });
    event.currentTarget.reset();
  }

  async function submitSavedSearch(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const payload = {
      name: form.get('name'),
      filters_json: { location: form.get('location'), max_price_cents: Math.round(Number(form.get('max_price') || 0) * 100) || null },
      notify_similar: true,
      notify_price_drop: true,
    };
    await onCreateSavedSearch(payload);
    if (onCreateSearchAlert) {
      await onCreateSearchAlert({
        name: `${payload.name} alert`,
        filters_json: payload.filters_json,
        email_enabled: true,
        push_enabled: true,
        price_drop_alert: true,
        availability_alert: true,
      });
    }
    event.currentTarget.reset();
  }

  async function submitExtraService(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateExtraService({
      car_id: form.get('car_id') ? Number(form.get('car_id')) : null,
      name: form.get('name'),
      service_type: form.get('service_type'),
      price_cents: Math.round(Number(form.get('price') || 0) * 100),
      quantity: Number(form.get('quantity') || 1),
      currency: 'MAD',
      available: true,
      rules: form.get('rules') || null,
    });
    event.currentTarget.reset();
  }

  async function submitBusinessAccount(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateBusinessAccount({
      company_name: form.get('company_name'),
      tax_identifier: form.get('tax_identifier') || null,
      billing_email: form.get('billing_email'),
      monthly_invoice: true,
      corporate_discount_bps: Number(form.get('corporate_discount_bps') || 0),
    });
    event.currentTarget.reset();
  }

  async function submitLongTerm(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateLongTermRental({
      car_id: Number(form.get('car_id')),
      weekly_discount_bps: Number(form.get('weekly_discount_bps') || 800),
      monthly_discount_bps: Number(form.get('monthly_discount_bps') || 1800),
      long_term_deposit_cents: Math.round(Number(form.get('deposit') || 0) * 100),
      maintenance_check_interval_days: Number(form.get('maintenance_days') || 30),
    });
    event.currentTarget.reset();
  }

  async function submitBlacklist(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateBlacklistEntry({
      subject_type: form.get('subject_type'),
      value: form.get('value'),
      reason: form.get('reason'),
    });
    event.currentTarget.reset();
  }

  async function submitExport(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateExportReport({ report_type: form.get('report_type'), format: form.get('format'), params_json: { source: 'ops_console' } });
    event.currentTarget.reset();
  }

  async function submitWebhook(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateWebhook({
      url: form.get('url'),
      secret: form.get('secret') || null,
      events: String(form.get('events') || '').split(',').map((item) => item.trim()).filter(Boolean),
      active: true,
    });
    event.currentTarget.reset();
  }

  async function submitMobile(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onRegisterMobileDevice({
      platform: form.get('platform'),
      device_token: form.get('device_token'),
      device_name: form.get('device_name') || null,
      app_version: form.get('app_version') || null,
      push_enabled: form.get('push_enabled') === 'on',
    });
    event.currentTarget.reset();
  }

  async function submitImpersonation(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onStartImpersonation({ target_user_id: Number(form.get('target_user_id')), reason: form.get('reason') });
    event.currentTarget.reset();
  }

  async function submitDemandSignal(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateDemandSignal({
      city: form.get('city'),
      start_date: form.get('start_date'),
      end_date: form.get('end_date'),
      signal_type: form.get('signal_type'),
      demand_index: Number(form.get('demand_index') || 70),
      price_multiplier: Number(form.get('price_multiplier') || 1.1),
      reason: form.get('reason') || null,
    });
    event.currentTarget.reset();
  }

  return (
    <section className="workspace-grid operations-grid">
      <div className="tool-panel">
        <div className="panel-heading"><Bell size={20} /><h2>Notifications</h2></div>
        <MiniRows
          items={notifications.slice(0, 6)}
          empty="No notifications."
          render={(item) => <div className="dense-row" key={item.id}><span>{item.title}</span><Status value={item.read_at ? 'read' : 'new'} /><strong>{formatDate(item.created_at)}</strong></div>}
        />
      </div>

      <div className="tool-panel">
        <div className="panel-heading"><WalletCards size={20} /><h2>Deposits</h2></div>
        <MiniRows
          items={deposits.slice(0, 6)}
          empty="No deposit history."
          render={(item) => <div className="dense-row" key={item.id}><span>Booking #{item.booking_id}</span><Status value={item.status} /><strong>{formatMoney(item.amount_cents, item.currency)}</strong></div>}
        />
      </div>

      <div className="tool-panel wide-panel">
        <div className="panel-heading"><FileWarning size={20} /><h2>Damage claims</h2></div>
        {isOwner && (
          <form className="form-grid compact-grid" onSubmit={submitDamage}>
            <label className="field"><input name="booking_id" type="number" min="1" placeholder="Booking ID" required /></label>
            <label className="field"><input name="title" placeholder="Claim title" required /></label>
            <label className="field"><input name="estimated_repair" type="number" min="0" step="1" placeholder="Repair MAD" /></label>
            <label className="field"><input name="proof_urls" placeholder="Proof URLs, comma separated" /></label>
            <textarea className="full-span" name="description" placeholder="Damage report" required />
            <button className="primary-action full-span" disabled={busy}><FileWarning size={16} />Open claim</button>
          </form>
        )}
        <MiniRows
          items={damageClaims.slice(0, 6)}
          empty="No damage claims."
          render={(item) => <div className="dense-row" key={item.id}><span>{item.title}</span><Status value={item.status} /><strong>{formatMoney(item.estimated_repair_cents, 'MAD')}</strong></div>}
        />
      </div>

      {isOwner && (
        <>
          <div className="tool-panel wide-panel">
            <div className="panel-heading"><LineChart size={20} /><h2>Advanced owner dashboard</h2></div>
            <div className="ops-grid compact-ops">
              <div className="ops-metric"><span>Net profit</span><strong>{formatMoney(ownerAdvanced?.net_profit_estimate_cents || 0, 'MAD')}</strong></div>
              <div className="ops-metric"><span>Maintenance</span><strong>{formatMoney(ownerAdvanced?.maintenance_cost_cents || 0, 'MAD')}</strong></div>
              <div className="ops-metric"><span>Renewals</span><strong>{ownerAdvanced?.document_renewal_alerts?.length || 0}</strong></div>
              <div className="ops-metric"><span>Low performers</span><strong>{ownerAdvanced?.low_performance_vehicles?.length || 0}</strong></div>
            </div>
            <MiniRows
              items={ownerAdvanced?.top_vehicles || []}
              empty="No vehicle revenue yet."
              render={(item) => <div className="dense-row" key={item.car_id}><span>{item.label}</span><span>top</span><strong>{formatMoney(item.revenue_cents, 'MAD')}</strong></div>}
            />
          </div>

          <div className="tool-panel">
            <div className="panel-heading"><ShieldCheck size={20} /><h2>Owner level</h2></div>
            <div className="ops-metric single-metric"><span>{ownerVerification?.level || 'new_owner'}</span><strong>{ownerVerification?.average_rating || 'New'}</strong></div>
            <MiniRows
              items={ownerQuality ? [ownerQuality] : []}
              empty="No quality metrics."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.average_response_time_minutes} min response</span><Status value={`${item.acceptance_rate}% accept`} /><strong>{item.completed_trips} trips</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Wrench size={20} /><h2>Maintenance</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitMaintenance}>
              <select name="car_id" required>{ownerCars.map((car) => <option key={car.id} value={car.id}>{car.make} {car.model}</option>)}</select>
              <select name="maintenance_type" defaultValue="oil_change"><option value="oil_change">Oil change</option><option value="tire_replacement">Tires</option><option value="insurance_renewal">Insurance</option><option value="technical_inspection">Technical inspection</option></select>
              <select name="status" defaultValue="scheduled"><option value="scheduled">Scheduled</option><option value="in_progress">In progress</option><option value="completed">Completed</option></select>
              <label className="field"><input name="due_date" type="date" /></label>
              <label className="field"><input name="cost" type="number" min="0" step="1" placeholder="Cost MAD" /></label>
              <label className="toggle-field"><input name="unavailable" type="checkbox" /><Wrench size={16} /><span>Unavailable</span></label>
              <textarea className="full-span" name="notes" placeholder="Maintenance notes" />
              <button className="primary-action full-span" disabled={busy}><Wrench size={16} />Save maintenance</button>
            </form>
            <MiniRows
              items={maintenanceRecords.slice(0, 5)}
              empty="No maintenance records."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.maintenance_type}</span><Status value={item.status} /><strong>{item.due_date || 'No date'}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Briefcase size={20} /><h2>Extras and services</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitExtraService}>
              <select name="car_id"><option value="">Fleet-wide</option>{ownerCars.map((car) => <option key={car.id} value={car.id}>{car.make} {car.model}</option>)}</select>
              <select name="service_type" defaultValue="airport_delivery"><option value="child_seat">Child seat</option><option value="gps_device">GPS</option><option value="wifi_hotspot">Wi-Fi</option><option value="extra_driver">Extra driver</option><option value="airport_delivery">Airport</option><option value="hotel_delivery">Hotel</option><option value="premium_cleaning">Cleaning</option><option value="full_fuel_package">Fuel</option></select>
              <label className="field"><input name="name" placeholder="Service name" required /></label>
              <label className="field"><input name="price" type="number" min="0" placeholder="Price MAD" required /></label>
              <label className="field"><input name="quantity" type="number" min="0" defaultValue="1" /></label>
              <label className="field"><input name="rules" placeholder="Rules" /></label>
              <button className="primary-action full-span" disabled={busy}><Briefcase size={16} />Add extra</button>
            </form>
            <MiniRows
              items={ownerExtras.slice(0, 6)}
              empty="No extras configured."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.name}</span><Status value={item.service_type} /><strong>{formatMoney(item.price_cents, item.currency)}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Sparkles size={20} /><h2>Pricing assistant</h2></div>
            <button className="secondary-action full-width" disabled={busy} onClick={onGeneratePricingRecommendations}><RefreshCw size={16} />Generate advice</button>
            <MiniRows
              items={pricingRecommendations.slice(0, 6)}
              empty="No pricing recommendations."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.message}</span><Status value={`${item.suggested_delta_percent}%`} /><strong>{item.confidence}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><CalendarDays size={20} /><h2>Demand calendar</h2></div>
            <MiniRows
              items={demandSignals.slice(0, 6)}
              empty="No demand signals."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.city}</span><Status value={item.signal_type} /><strong>{item.demand_index}</strong></div>}
            />
          </div>
        </>
      )}

      {isRenter && (
        <>
          <div className="tool-panel">
            <div className="panel-heading"><UserCheck size={20} /><h2>Renter trust</h2></div>
            <div className="ops-metric single-metric"><span>{renterTrust?.level || 'new_renter'}</span><strong>{renterTrust?.completed_bookings || 0} trips</strong></div>
            <MiniRows
              items={renterTrust ? [renterTrust] : []}
              empty="No trust badge yet."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.damage_claims} claims</span><Status value={item.document_verified ? 'verified' : 'pending'} /><strong>{item.late_returns} late</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Heart size={20} /><h2>Favorites and alerts</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitSavedSearch}>
              <label className="field"><input name="name" placeholder="Search name" required /></label>
              <label className="field"><input name="location" placeholder="City" /></label>
              <label className="field"><input name="max_price" type="number" min="0" placeholder="Max MAD/day" /></label>
              <button className="primary-action" disabled={busy}><Bell size={16} />Save</button>
            </form>
            <MiniRows
              items={[...favorites.slice(0, 2), ...savedSearches.slice(0, 2), ...searchAlerts.slice(0, 2)]}
              empty="No favorites, searches, or alerts."
              render={(item) => <div className="dense-row" key={`${item.car_id || item.user_id || 'item'}-${item.id}`}><span>{item.car ? `${item.car.make} ${item.car.model}` : item.name}</span><span>{item.car ? 'favorite' : item.price_drop_alert !== undefined ? 'alert' : 'search'}</span><strong>{formatDate(item.created_at)}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><GitCompare size={20} /><h2>Vehicle comparison</h2></div>
            <div className="compare-grid">
              {comparison.slice(0, 4).map((item) => (
                <article className="compare-card" key={item.car.id}>
                  <strong>{item.car.make} {item.car.model}</strong>
                  <span>{formatMoney(item.car.daily_rate_cents, item.car.currency)} / day</span>
                  <span>{item.car.average_rating || 'New'} rating</span>
                  <span>{formatMoney(item.deposit_cents, item.car.currency)} deposit</span>
                  <span>{item.mileage_limit_km_per_day} km/day</span>
                  <Status value={item.delivery_available ? 'delivery' : 'pickup'} />
                </article>
              ))}
              {!comparison.length && <p>No cars selected for comparison yet.</p>}
            </div>
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><LineChart size={20} /><h2>Ranked cars</h2></div>
            <MiniRows
              items={rankedCars.slice(0, 5)}
              empty="No ranked cars."
              render={(item) => <div className="dense-row" key={item.car.id}><span>{item.car.make} {item.car.model}</span><Status value={`${item.score} score`} /><strong>{item.car.location_city}</strong></div>}
            />
          </div>
        </>
      )}

      {(isRenter || isOwner) && (
        <>
          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Building2 size={20} /><h2>Business rentals</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitBusinessAccount}>
              <label className="field"><input name="company_name" placeholder="Company name" required /></label>
              <label className="field"><input name="tax_identifier" placeholder="Tax identifier" /></label>
              <label className="field"><input name="billing_email" type="email" placeholder="Billing email" required /></label>
              <label className="field"><input name="corporate_discount_bps" type="number" min="0" max="10000" placeholder="Discount bps" /></label>
              <button className="primary-action full-span" disabled={busy}><Building2 size={16} />Submit company</button>
            </form>
            <MiniRows
              items={businessAccounts.slice(0, 5)}
              empty="No business accounts."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.company_name}</span><Status value={item.status} /><strong>{item.corporate_discount_bps} bps</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><CalendarDays size={20} /><h2>Long-term rentals</h2></div>
            {isRenter && (
              <form className="form-grid compact-grid" onSubmit={submitLongTerm}>
                <select name="car_id" required>{carOptions.slice(0, 20).map((car) => <option key={car.id} value={car.id}>{car.make} {car.model}</option>)}</select>
                <label className="field"><input name="weekly_discount_bps" type="number" min="0" max="10000" defaultValue="800" /></label>
                <label className="field"><input name="monthly_discount_bps" type="number" min="0" max="10000" defaultValue="1800" /></label>
                <label className="field"><input name="deposit" type="number" min="0" placeholder="Deposit MAD" /></label>
                <label className="field"><input name="maintenance_days" type="number" min="7" defaultValue="30" /></label>
                <button className="primary-action full-span" disabled={busy}><CalendarDays size={16} />Request</button>
              </form>
            )}
            <MiniRows
              items={longTermRentals.slice(0, 5)}
              empty="No long-term rental requests."
              render={(item) => <div className="dense-row" key={item.id}><span>Car #{item.car_id}</span><Status value={item.status} /><strong>{item.monthly_discount_bps} bps</strong></div>}
            />
          </div>
        </>
      )}

      <div className="tool-panel wide-panel">
        <div className="panel-heading"><Smartphone size={20} /><h2>Mobile readiness</h2></div>
        <form className="form-grid compact-grid" onSubmit={submitMobile}>
          <select name="platform" defaultValue="web"><option value="web">Web</option><option value="ios">iOS</option><option value="android">Android</option></select>
          <label className="field"><input name="device_token" placeholder="Device token" required /></label>
          <label className="field"><input name="device_name" placeholder="Device name" /></label>
          <label className="field"><input name="app_version" placeholder="App version" defaultValue="1.0.0" /></label>
          <label className="toggle-field"><input name="push_enabled" type="checkbox" defaultChecked /><Bell size={16} /><span>Push</span></label>
          <button className="primary-action full-span" disabled={busy}><Smartphone size={16} />Register device</button>
        </form>
        <MiniRows
          items={mobileDevices.slice(0, 4)}
          empty="No mobile devices."
          render={(item) => <div className="dense-row" key={item.id}><span>{item.device_name || item.platform}</span><Status value={item.platform} /><strong>{item.app_version || 'v1'}</strong></div>}
        />
      </div>



      <div className="tool-panel wide-panel">
        <div className="panel-heading"><ClipboardList size={20} /><h2>Legal and platform depth</h2></div>
        <div className="ops-grid compact-ops">
          <div className="ops-metric"><span>Lost items</span><strong>{deepOps.lostItems?.length || 0}</strong></div>
          <div className="ops-metric"><span>Payouts</span><strong>{deepOps.ownerPayouts?.length || 0}</strong></div>
          <div className="ops-metric"><span>Terms</span><strong>{deepOps.termsAcceptance?.length || 0}</strong></div>
          <div className="ops-metric"><span>Privacy</span><strong>{deepOps.privacyRequests?.length || 0}</strong></div>
        </div>
        <MiniRows
          items={[...(deepOps.featureFlags || []).slice(0, 3), ...(deepOps.seoPages || []).slice(0, 3)]}
          empty="No feature flags or SEO pages."
          render={(item) => <div className="dense-row" key={`${item.key || item.slug}-${item.id}`}><span>{item.label || item.title}</span><Status value={item.status || item.city || 'seo'} /><strong>{item.key || item.slug}</strong></div>}
        />
        {deepOps.platformHealth && (
          <div className="dense-row"><span>Platform health</span><Status value={deepOps.platformHealth.api_status} /><strong>{deepOps.platformHealth.error_rate_percent}% errors</strong></div>
        )}
      </div>

      <div className="tool-panel wide-panel">
        <div className="panel-heading"><ShieldCheck size={20} /><h2>AI safety operations</h2></div>
        <div className="ops-grid compact-ops">
          <div className="ops-metric"><span>Damage AI</span><strong>{safetyOps.damageComparisons?.length || 0}</strong></div>
          <div className="ops-metric"><span>OCR docs</span><strong>{safetyOps.documentOcr?.length || 0}</strong></div>
          <div className="ops-metric"><span>Key handovers</span><strong>{safetyOps.keyHandovers?.length || 0}</strong></div>
          <div className="ops-metric"><span>Risk labels</span><strong>{safetyOps.bookingRiskAssessments?.length || 0}</strong></div>
        </div>
        <MiniRows
          items={[...(safetyOps.damageComparisons || []).slice(0, 2), ...(safetyOps.accidentReports || []).slice(0, 2), ...(safetyOps.fraudRules || []).slice(0, 2), ...(safetyOps.databaseBackups || []).slice(0, 1)]}
          empty="No AI safety operations loaded."
          render={(item) => (
            <div className="dense-row" key={`${item.status || item.action || item.health_status}-${item.id}`}>
              <span>{item.name || item.title || item.description || `Booking #${item.booking_id || item.id}`}</span>
              <Status value={item.status || item.action || item.health_status || item.risk_label} />
              <strong>{item.new_damage_detected ? "damage" : item.insurance_claim_id || item.commission_bps || item.size_bytes || "review"}</strong>
            </div>
          )}
        />
        <div className="dense-row"><span>Policies, fees, reports</span><Status value="tracked" /><strong>{(safetyOps.vehiclePolicies?.length || 0) + (safetyOps.policyViolations?.length || 0) + (safetyOps.trafficFines?.length || 0) + (safetyOps.tollFees?.length || 0)}</strong></div>
        <div className="dense-row"><span>Education and announcements</span><Status value="live" /><strong>{(safetyOps.ownerEducation?.length || 0) + (safetyOps.renterEducation?.length || 0) + (safetyOps.announcements?.length || 0)}</strong></div>
      </div>

      <div className="tool-panel">
        <div className="panel-heading"><Languages size={20} /><h2>Morocco localization</h2></div>
        <div className="dense-list compact-list">
          <div className="dense-row"><span>Currency</span><Status value={localization?.default_currency || 'MAD'} /><strong>MAD</strong></div>
          <div className="dense-row"><span>Languages</span><span>{localization?.supported_languages?.join(', ') || 'en, fr, ar'}</span><strong>RTL ar</strong></div>
          <div className="dense-row"><span>Airports</span><span>pickup</span><strong>{localization?.airports?.length || 0}</strong></div>
        </div>
      </div>

      {isAdmin && (
        <>
          <div className="tool-panel wide-panel">
            <div className="panel-heading"><KeyRound size={20} /><h2>Impersonation</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitImpersonation}>
              <label className="field"><input name="target_user_id" type="number" min="1" placeholder="User ID" required /></label>
              <label className="field full-span"><input name="reason" placeholder="Debug reason" required minLength="8" /></label>
              <button className="primary-action full-span" disabled={busy || user?.role !== 'super_admin'}><KeyRound size={16} />View as user</button>
            </form>
            <MiniRows
              items={impersonationSessions.slice(0, 5)}
              empty="No impersonation sessions."
              render={(item) => <div className="dense-row" key={item.id}><span>User #{item.target_user_id}</span><Status value={item.status} /><strong>{item.read_only ? 'read-only' : 'write'}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Ban size={20} /><h2>Blacklist</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitBlacklist}>
              <select name="subject_type" defaultValue="email"><option value="license_plate">Plate</option><option value="vin">VIN</option><option value="phone">Phone</option><option value="email">Email</option><option value="payment_card">Card</option></select>
              <label className="field"><input name="value" placeholder="Value" required /></label>
              <label className="field full-span"><input name="reason" placeholder="Reason" required /></label>
              <button className="primary-action full-span" disabled={busy}><Ban size={16} />Block</button>
            </form>
            <MiniRows
              items={blacklistEntries.slice(0, 6)}
              empty="No blacklist entries."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.value}</span><Status value={item.subject_type} /><strong>{item.active ? 'active' : 'off'}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><ClipboardList size={20} /><h2>Moderation queues</h2></div>
            <MiniRows
              items={moderationQueue.slice(0, 8)}
              empty="No moderation items."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.summary}</span><Status value={item.queue_type} /><strong>{item.priority}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><AlertTriangle size={20} /><h2>No-shows and conflicts</h2></div>
            <button className="secondary-action full-width" disabled={busy} onClick={onScanAvailabilityConflicts}><RefreshCw size={16} />Scan conflicts</button>
            <MiniRows
              items={[...noShowRecords.slice(0, 3), ...availabilityConflicts.slice(0, 4)]}
              empty="No no-shows or availability conflicts."
              render={(item) => <div className="dense-row" key={`${item.conflict_type || 'no-show'}-${item.id}`}><span>{item.description || `Booking #${item.booking_id}`}</span><Status value={item.conflict_type || item.status} /><strong>{item.severity || formatMoney(item.fee_cents, 'MAD')}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><MapPinned size={20} /><h2>Activity heatmap</h2></div>
            <div className="ops-grid compact-ops">
              <div className="ops-metric"><span>Booked cities</span><strong>{Object.keys(activityHeatmap?.booked_cities || {}).length}</strong></div>
              <div className="ops-metric"><span>Fraud cities</span><strong>{Object.keys(activityHeatmap?.high_fraud_risk_cities || {}).length}</strong></div>
              <div className="ops-metric"><span>Low supply</span><strong>{Object.keys(activityHeatmap?.low_supply_cities || {}).length}</strong></div>
              <div className="ops-metric"><span>High demand</span><strong>{Object.keys(activityHeatmap?.high_demand_cities || {}).length}</strong></div>
            </div>
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Gauge size={20} /><h2>Financial control</h2></div>
            <div className="ops-grid compact-ops">
              <div className="ops-metric"><span>Pending payouts</span><strong>{formatMoney(financialControl?.pending_payouts_cents || 0, 'MAD')}</strong></div>
              <div className="ops-metric"><span>Paid payouts</span><strong>{formatMoney(financialControl?.paid_payouts_cents || 0, 'MAD')}</strong></div>
              <div className="ops-metric"><span>Deposit logs</span><strong>{financialControl?.deposit_logs?.length || 0}</strong></div>
              <div className="ops-metric"><span>Failed payouts</span><strong>{financialControl?.failed_payouts || 0}</strong></div>
            </div>
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Download size={20} /><h2>Export reports</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitExport}>
              <select name="report_type" defaultValue="bookings"><option value="bookings">Bookings</option><option value="payments">Payments</option><option value="payouts">Payouts</option><option value="taxes">Taxes</option><option value="users">Users</option><option value="vehicles">Vehicles</option><option value="damage_claims">Damage claims</option><option value="reviews">Reviews</option></select>
              <select name="format" defaultValue="csv"><option value="csv">CSV</option><option value="pdf">PDF</option></select>
              <button className="primary-action" disabled={busy}><Download size={16} />Export</button>
            </form>
            <MiniRows
              items={exportReports.slice(0, 5)}
              empty="No reports."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.report_type}</span><Status value={item.status} /><strong>{item.format}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><Plug size={20} /><h2>Webhooks</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitWebhook}>
              <label className="field full-span"><input name="url" placeholder="https://example.com/webhooks" required /></label>
              <label className="field"><input name="secret" placeholder="Secret" /></label>
              <label className="field"><input name="events" placeholder="booking.created, payment.succeeded" /></label>
              <button className="primary-action full-span" disabled={busy}><Plug size={16} />Save webhook</button>
            </form>
            <MiniRows
              items={webhooks.slice(0, 4)}
              empty="No webhooks."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.url}</span><Status value={item.active ? 'active' : 'off'} /><button className="secondary-action compact" disabled={busy} onClick={() => onTestWebhook(item.id)}>Test</button></div>}
            />
            <MiniRows
              items={webhookDeliveries.slice(0, 3)}
              empty="No deliveries."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.event_type}</span><Status value={item.status} /><strong>{item.response_code || item.attempts}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><ClipboardList size={20} /><h2>Reason codes</h2></div>
            <MiniRows
              items={reasonCodes.slice(0, 8)}
              empty="No reason codes."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.label}</span><Status value={item.category} /><strong>{item.code}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><AlertTriangle size={20} /><h2>Abuse protection</h2></div>
            <MiniRows
              items={securityEvents.slice(0, 6)}
              empty="No security alerts."
              render={(item) => <div className="dense-row" key={item.id}><span>{item.event_type}</span><Status value={item.severity} /><strong>{item.ip_address || 'device'}</strong></div>}
            />
          </div>

          <div className="tool-panel wide-panel">
            <div className="panel-heading"><CalendarDays size={20} /><h2>Demand controls</h2></div>
            <form className="form-grid compact-grid" onSubmit={submitDemandSignal}>
              <label className="field"><input name="city" placeholder="City" required /></label>
              <select name="signal_type" defaultValue="weekend"><option value="summer_holiday">Summer</option><option value="eid">Eid</option><option value="weekend">Weekend</option><option value="airport_peak">Airport</option><option value="city_event">Event</option></select>
              <label className="field"><input name="start_date" type="date" required /></label>
              <label className="field"><input name="end_date" type="date" required /></label>
              <label className="field"><input name="demand_index" type="number" min="0" max="100" defaultValue="75" /></label>
              <label className="field"><input name="price_multiplier" type="number" min="0.1" step="0.05" defaultValue="1.15" /></label>
              <label className="field full-span"><input name="reason" placeholder="Reason" /></label>
              <button className="primary-action full-span" disabled={busy}><CalendarDays size={16} />Add signal</button>
            </form>
          </div>
        </>
      )}

      <div className="tool-panel wide-panel">
        <div className="panel-heading"><ClipboardList size={20} /><h2>Policy signals</h2></div>
        <MiniRows
          items={pricingRecommendations.slice(0, 3)}
          empty="No policy signals."
          render={(item) => <div className="dense-row" key={item.id}><span>{item.message}</span><Status value={item.recommendation_type} /><strong>{shortJson(item.metadata_json)}</strong></div>}
        />
      </div>
    </section>
  );
}
