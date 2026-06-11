import { Bot, CalendarCheck, CarFront, Command, LogOut, Search, ShieldCheck, UserRound, Wrench } from 'lucide-react';
import { NeonLogo } from './NeonLogo.jsx';

function roleHome(role) {
  if (role === 'owner') return 'owner';
  if (role === 'admin' || role === 'super_admin') return 'admin';
  return 'renter';
}

export function NavBar({ activeView, setActiveView, user, onAuth, onLogout }) {
  const items = user
    ? [
        ...(user.role === 'renter' ? [{ id: 'renter', label: 'Browse', icon: Search }] : []),
        ...(user.role === 'owner' ? [{ id: 'owner', label: 'Fleet', icon: CarFront }] : []),
        ...(['admin', 'super_admin'].includes(user.role) ? [{ id: 'admin', label: 'Admin', icon: Command }] : []),
        { id: 'intelligence', label: 'AI', icon: Bot },
        { id: 'operations', label: 'Ops', icon: Wrench },
        { id: 'bookings', label: user.role === 'renter' ? 'Trips' : 'Bookings', icon: CalendarCheck },
        { id: 'profile', label: 'Profile', icon: UserRound },
      ]
    : [];

  return (
    <header className="topbar">
      <button className="logo-button" onClick={() => user ? setActiveView(roleHome(user.role)) : onAuth()} title="NeuroDrive home">
        <NeonLogo />
      </button>
      <nav className="nav-tabs" aria-label="Primary navigation">
        {items.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            className={activeView === id ? 'nav-tab active' : 'nav-tab'}
            onClick={() => setActiveView(id)}
            title={label}
          >
            <Icon size={17} />
            <span>{label}</span>
          </button>
        ))}
      </nav>
      <div className="session-actions">
        {user ? (
          <>
            <span className="trust-chip"><ShieldCheck size={15} />{user.role}</span>
            <button className="icon-button" onClick={onLogout} title="Sign out"><LogOut size={18} /></button>
          </>
        ) : (
          <button className="primary-action compact" onClick={onAuth}><UserRound size={17} /> Sign in</button>
        )}
      </div>
    </header>
  );
}
