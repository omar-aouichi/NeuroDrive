import { ArrowLeft, LockKeyhole, Mail, Phone, ShieldCheck, UserRound } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext.jsx';
import { NeonLogo } from './NeonLogo.jsx';

export function AuthPage({ requestedRole = 'renter', initialMode = 'login', onBack, onDone }) {
  const { login, register } = useAuth();
  const [mode, setMode] = useState(initialMode);
  const [role, setRole] = useState(requestedRole === 'admin' ? 'renter' : requestedRole);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setMode(initialMode);
    setRole(requestedRole === 'admin' ? 'renter' : requestedRole);
  }, [requestedRole, initialMode]);

  async function submit(event) {
    event.preventDefault();
    setError('');
    setBusy(true);
    const form = new FormData(event.currentTarget);
    const payload = Object.fromEntries(form.entries());
    try {
      let nextUser;
      if (mode === 'login') {
        nextUser = await login({ email: payload.email, password: payload.password });
      } else {
        nextUser = await register({
          email: payload.email,
          password: payload.password,
          full_name: payload.full_name,
          phone: payload.phone || null,
          role,
        });
      }
      onDone(nextUser);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-page">
      <header className="public-topbar auth-topbar">
        <button className="logo-button" onClick={onBack} title="Back home"><NeonLogo /></button>
        <button className="secondary-action" onClick={onBack}><ArrowLeft size={17} />Back</button>
      </header>

      <main className="auth-page-layout">
        <section className="auth-copy-panel">
          <span className="eyebrow"><ShieldCheck size={16} /> Secure access</span>
          <h1>{requestedRole === 'admin' ? 'Admin operations portal' : requestedRole === 'owner' ? 'Owner fleet command' : 'Renter mobility account'}</h1>
          <p>Sign in before continuing. Each role opens a different page with the tools that match the account.</p>
          <div className="auth-role-hints">
            <span>Renter: browse and book cars</span>
            <span>Owner: manage fleet and availability</span>
            <span>Admin: platform dashboards and controls</span>
          </div>
        </section>

        <section className="auth-modal auth-page-card" aria-label="Authentication">
          <div className="modal-head">
            <span className="eyebrow">{mode === 'login' ? 'Welcome back' : 'Create account'}</span>
            <h2>{mode === 'login' ? 'Login' : 'Register'}</h2>
          </div>
          <div className="segmented" role="tablist">
            <button className={mode === 'login' ? 'active' : ''} onClick={() => setMode('login')}>Login</button>
            <button className={mode === 'register' ? 'active' : ''} onClick={() => setMode('register')} disabled={requestedRole === 'admin'}>Register</button>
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
      </main>
    </div>
  );
}
