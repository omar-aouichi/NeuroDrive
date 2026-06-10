import { CalendarDays, MapPin, Search, SlidersHorizontal, Zap } from 'lucide-react';

export function SearchPanel({ filters, onChange, onSearch, loading }) {
  function update(event) {
    const { name, value, type, checked } = event.target;
    onChange({ ...filters, [name]: type === 'checkbox' ? checked : value });
  }

  return (
    <form className="search-console" onSubmit={(event) => { event.preventDefault(); onSearch(filters); }}>
      <label className="field search-field"><MapPin size={17} /><input name="location" value={filters.location} onChange={update} placeholder="City, car name, model, or owner" /></label>
      <label className="field"><CalendarDays size={17} /><input name="available_from" value={filters.available_from} onChange={update} type="date" /></label>
      <label className="field"><CalendarDays size={17} /><input name="available_to" value={filters.available_to} onChange={update} type="date" /></label>
      <label className="toggle-field" title="Electric fleet only"><input name="electric" checked={filters.electric} onChange={update} type="checkbox" /><Zap size={17} /><span>EV</span></label>
      <label className="field price-field"><SlidersHorizontal size={17} /><input name="max_price" value={filters.max_price} onChange={update} inputMode="numeric" placeholder="Max daily" /></label>
      <button className="primary-action" disabled={loading}><Search size={18} />{loading ? 'Scanning...' : 'Search'}</button>
    </form>
  );
}
