import { Save, UserRound } from 'lucide-react';
import { useState } from 'react';

export function ProfilePanel({ user, onSave, busy }) {
  const [form, setForm] = useState({
    full_name: user?.full_name || '',
    phone: user?.phone || '',
    avatar_url: user?.avatar_url || '',
    bio: user?.bio || '',
  });

  function update(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  async function submit(event) {
    event.preventDefault();
    await onSave({ ...form, phone: form.phone || null, avatar_url: form.avatar_url || null, bio: form.bio || null });
  }

  return (
    <section className="tool-panel page-panel profile-panel">
      <div className="panel-heading"><UserRound size={20} /><h2>Profile</h2><span className="status-pill verified">{user?.role}</span></div>
      <form className="form-grid" onSubmit={submit}>
        <label className="field"><UserRound size={16} /><input name="full_name" value={form.full_name} onChange={update} placeholder="Full name" required /></label>
        <label className="field"><input name="phone" value={form.phone} onChange={update} placeholder="Phone" /></label>
        <label className="field full-span"><input name="avatar_url" value={form.avatar_url} onChange={update} placeholder="Avatar URL" /></label>
        <textarea className="full-span" name="bio" value={form.bio} onChange={update} placeholder="Bio" />
        <button className="primary-action" disabled={busy}><Save size={17} />Save profile</button>
      </form>
    </section>
  );
}
