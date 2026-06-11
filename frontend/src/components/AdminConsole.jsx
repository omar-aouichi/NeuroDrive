import { motion } from 'framer-motion';
import { Activity, AlertTriangle, BadgeDollarSign, ClipboardList, RefreshCw, ShieldCheck, Ticket, UsersRound } from 'lucide-react';
import { formatMoney } from '../api/client.js';

const metricIcons = {
  users: UsersRound,
  vehicles: Activity,
  bookings: ClipboardList,
  gross_revenue_cents: BadgeDollarSign,
  open_tickets: Ticket,
  high_risk_signals: AlertTriangle,
  pending_kyc: ShieldCheck,
};

const metricLabels = {
  users: 'Users',
  owners: 'Owners',
  renters: 'Renters',
  vehicles: 'Vehicles',
  bookings: 'Bookings',
  gross_revenue_cents: 'Revenue',
  open_tickets: 'Open tickets',
  open_disputes: 'Disputes',
  high_risk_signals: 'Risk signals',
  pending_kyc: 'Pending KYC',
  pending_vehicle_approvals: 'Vehicle review',
};

function renderMetric(key, value) {
  const Icon = metricIcons[key] || Activity;
  const display = key.includes('revenue') ? formatMoney(value, 'MAD') : value;
  return (
    <div className="ops-metric" key={key}>
      <Icon size={19} />
      <span>{metricLabels[key] || key}</span>
      <strong>{display}</strong>
    </div>
  );
}

export function AdminConsole({ dashboard, analytics, users, fraud, coupons, auditLogs, onRefresh, onCreateCoupon, busy }) {
  async function submitCoupon(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateCoupon({
      code: form.get('code'),
      discount_type: form.get('discount_type'),
      discount_value: Number(form.get('discount_value')),
      max_redemptions: Number(form.get('max_redemptions') || 100),
      active: true,
    });
    event.currentTarget.reset();
  }

  return (
    <motion.section className="admin-console" initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}>
      <div className="section-head">
        <div>
          <span className="eyebrow">Super admin</span>
          <h2>Platform command</h2>
        </div>
        <button className="secondary-action" onClick={onRefresh} disabled={busy}><RefreshCw size={16} />Refresh</button>
      </div>

      <div className="ops-grid">
        {dashboard ? Object.entries(dashboard).map(([key, value]) => renderMetric(key, value)) : renderMetric('users', 0)}
      </div>

      <div className="ops-layout">
        <div className="tool-panel">
          <div className="panel-heading"><UsersRound size={20} /><h2>Users</h2></div>
          <div className="dense-list">
            {users.slice(0, 8).map((user) => (
              <div className="dense-row" key={user.id}>
                <span>{user.full_name}</span>
                <span>{user.role}</span>
                <strong>{user.email}</strong>
              </div>
            ))}
          </div>
        </div>

        <div className="tool-panel">
          <div className="panel-heading"><AlertTriangle size={20} /><h2>Fraud signals</h2></div>
          <div className="dense-list">
            {fraud.slice(0, 6).map((item) => (
              <div className="dense-row" key={item.id}>
                <span>{item.signal_type}</span>
                <span className={`status-pill ${item.severity}`}>{item.severity}</span>
                <strong>{item.score}</strong>
              </div>
            ))}
            {!fraud.length && <p>No fraud signals.</p>}
          </div>
        </div>

        <div className="tool-panel">
          <div className="panel-heading"><BadgeDollarSign size={20} /><h2>Coupons</h2></div>
          <form className="form-grid compact-grid" onSubmit={submitCoupon}>
            <label className="field"><input name="code" placeholder="Code" required /></label>
            <select name="discount_type" defaultValue="percent"><option value="percent">Percent</option><option value="fixed">Fixed</option></select>
            <label className="field"><input name="discount_value" type="number" min="1" placeholder="Value" required /></label>
            <label className="field"><input name="max_redemptions" type="number" min="1" placeholder="Uses" /></label>
            <button className="primary-action full-span" disabled={busy}>Create</button>
          </form>
          <div className="dense-list compact-list">
            {coupons.slice(0, 5).map((coupon) => <div className="dense-row" key={coupon.id}><span>{coupon.code}</span><span>{coupon.discount_type}</span><strong>{coupon.discount_value}</strong></div>)}
          </div>
        </div>

        <div className="tool-panel">
          <div className="panel-heading"><Activity size={20} /><h2>Analytics</h2></div>
          <div className="analytics-stack">
            {Object.entries(analytics?.booking_statuses || {}).map(([key, value]) => (
              <div className="bar-row" key={key}><span>{key}</span><i style={{ width: `${Math.min(100, value * 18)}%` }} /><strong>{value}</strong></div>
            ))}
          </div>
        </div>
      </div>

      <div className="tool-panel page-panel wide-audit">
        <div className="panel-heading"><ClipboardList size={20} /><h2>Audit trail</h2></div>
        <div className="dense-list">
          {auditLogs.slice(0, 8).map((log) => <div className="dense-row" key={log.id}><span>{log.action}</span><span>{log.entity_type}</span><strong>{new Date(log.created_at).toLocaleString()}</strong></div>)}
          {!auditLogs.length && <p>No audit events yet.</p>}
        </div>
      </div>
    </motion.section>
  );
}
