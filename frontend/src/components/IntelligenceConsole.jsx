import { motion } from 'framer-motion';
import { Bot, LifeBuoy, LineChart, Send, ShieldCheck, WalletCards, Zap } from 'lucide-react';
import { formatMoney } from '../api/client.js';

export function IntelligenceConsole({ recommendations, wallet, tickets, ownerAnalytics, kycCases, onCreateTicket, onSubmitKyc, busy, user }) {
  async function submitTicket(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await onCreateTicket({
      subject: form.get('subject'),
      category: form.get('category') || 'general',
      priority: form.get('priority') || 'normal',
      description: form.get('description'),
    });
    event.currentTarget.reset();
  }

  return (
    <motion.section className="workspace-grid intelligence-grid" initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}>
      <div className="tool-panel wide-panel">
        <div className="panel-heading"><Bot size={20} /><h2>AI recommendations</h2></div>
        <div className="recommendation-list">
          {recommendations.map((item) => (
            <article className="recommendation-row" key={item.car.id}>
              <strong>{item.car.make} {item.car.model}</strong>
              <span>{item.score}% match</span>
              <p>{item.reasons.join(' / ')}</p>
            </article>
          ))}
          {!recommendations.length && <p>No recommendations yet.</p>}
        </div>
      </div>

      <div className="tool-panel">
        <div className="panel-heading"><WalletCards size={20} /><h2>Wallet</h2></div>
        <div className="wallet-balance">
          <strong>{formatMoney(wallet?.balance_cents || 0, wallet?.currency || 'MAD')}</strong>
          <span>{wallet?.reward_points || 0} points</span>
        </div>
      </div>

      <div className="tool-panel">
        <div className="panel-heading"><ShieldCheck size={20} /><h2>KYC</h2></div>
        <div className="dense-list compact-list">
          {kycCases.slice(0, 4).map((item) => <div className="dense-row" key={item.id}><span>{item.provider}</span><span className={`status-pill ${item.status}`}>{item.status}</span><strong>{item.score}</strong></div>)}
          {!kycCases.length && <p>No KYC case.</p>}
        </div>
        <button className="secondary-action full-width" onClick={onSubmitKyc} disabled={busy}><Zap size={16} />Start KYC</button>
      </div>

      {user?.role === 'owner' && (
        <div className="tool-panel wide-panel">
          <div className="panel-heading"><LineChart size={20} /><h2>Owner analytics</h2></div>
          <div className="ops-grid compact-ops">
            <div className="ops-metric"><span>Vehicles</span><strong>{ownerAnalytics?.vehicles || 0}</strong></div>
            <div className="ops-metric"><span>Bookings</span><strong>{ownerAnalytics?.bookings || 0}</strong></div>
            <div className="ops-metric"><span>Revenue</span><strong>{formatMoney(ownerAnalytics?.gross_revenue_cents || 0, 'MAD')}</strong></div>
            <div className="ops-metric"><span>Occupancy</span><strong>{ownerAnalytics?.occupancy_rate || 0}%</strong></div>
          </div>
        </div>
      )}

      <div className="tool-panel wide-panel">
        <div className="panel-heading"><LifeBuoy size={20} /><h2>Support center</h2></div>
        <form className="form-grid" onSubmit={submitTicket}>
          <label className="field"><input name="subject" placeholder="Subject" required /></label>
          <label className="field"><input name="category" placeholder="Category" /></label>
          <select name="priority" defaultValue="normal"><option value="normal">Normal</option><option value="high">High</option><option value="urgent">Urgent</option></select>
          <textarea className="full-span" name="description" placeholder="Message" required />
          <button className="primary-action"><Send size={16} />Send</button>
        </form>
        <div className="dense-list compact-list">
          {tickets.slice(0, 5).map((ticket) => <div className="dense-row" key={ticket.id}><span>{ticket.subject}</span><span className={`status-pill ${ticket.status}`}>{ticket.status}</span><strong>{ticket.priority}</strong></div>)}
        </div>
      </div>
    </motion.section>
  );
}
