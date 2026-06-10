import { LockKeyhole, Mail, Phone, UserRound, X } from 'lucide-react';
import { useState } from 'react';
import { useAuth } from '../context/AuthContext.jsx';

export function AuthModal({ open, onClose }) {
  const { login, register } = useAuth();
  const [mode, setMode] = useState('login');
  const [role, setRole] = useState('renter');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (!open) return null;

  async function submit(event) {
    event.preventDefault();
    setError('');
    setBusy(true);
    const form = new FormData(event.currentTarget);
    const payload = Object.fromEntries(form.entries());
    try {
      if (mode === 'login') {
        await login({ email: payload.email, password: payload.password });
      } else {
        await register({
          email: payload.email,
          password: payload.password,
          full_name: payload.full_name,
          phone: payload.phone || null,
          role,
        });
      }
      onClose();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="modal-backdrop" role="presentation">
      <section className="auth-modal" role="dialog" aria-modal="true" aria-label="Authentication">
        <button className="icon-button modal-close" onClick={onClose} title="Close"><X size={18} /></button>
        <div className="modal-head">
          <span className="eyebrow">Secure access</span>
          <h2>{mode === 'login' ? 'Welcome back' : 'Create account'}</h2>
        </div>
        <div className="segmented" role="tablist">
          <button className={mode === 'login' ? 'active' : ''} onClick={() => setMode('login')}>Login</button>
          <button className={mode === 'register' ? 'active' : ''} onClick={() => setMode('register')}>Register</button>
        </div>
        <form className="form-stack" onSubmit={submit}>
          {mode === 'register' && (
            <>
              <label className="field"><UserRound size={16} /><input name="full_name" placeholder="Full name" required minLength="2" /></label>
              <label className="field"><Phone size={16} /><input name="phone" placeholder="Phone" /></label>
              <div className="segmented role-select" aria-label="Account role">
                <button type="button" className={role === 'renter' ? 'active' : ''} onClick={() => setRole('renter')}>Renter</button>
                <button type="button" className={role === 'owner' ? 'active' : ''} onClick={() => setRole('owner')}>Owner</button>
              </div>
            </>
          )}
          <label className="field"><Mail size={16} /><input name="email" placeholder="Email" type="text" required /></label>
          <label className="field"><LockKeyhole size={16} /><input name="password" placeholder="Password" type="password" minLength="8" required /></label>
          {error && <p className="form-error">{error}</p>}
          <button className="primary-action" disabled={busy}>{busy ? 'Processing...' : mode === 'login' ? 'Login' : 'Register'}</button>
        </form>
      </section>
    </div>
  );
}
