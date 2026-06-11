import { BadgeCheck, CalendarDays, CarFront, FileUp, Gauge, MapPin, Plus, ShieldAlert, Zap } from 'lucide-react';
import { useState } from 'react';
import { formatMoney } from '../api/client.js';

const today = new Date().toISOString().slice(0, 10);
const future = new Date(Date.now() + 1000 * 60 * 60 * 24 * 45).toISOString().slice(0, 10);

const emptyCar = {
  make: '', model: '', year: new Date().getFullYear(), category: 'electric sedan', location_city: '', location_country: 'Morocco',
  pickup_address: '', daily_rate: '89', seats: 5, transmission: 'automatic', electric: true, autonomy_score: 88,
  image_url: '', description: '', availability_start: today, availability_end: future,
};

export function OwnerConsole({ certification, cars, onCertification, onCreateCar, busy }) {
  const [car, setCar] = useState(emptyCar);
  const verified = certification?.status === 'verified';

  function updateCar(event) {
    const { name, value, type, checked } = event.target;
    setCar((current) => ({ ...current, [name]: type === 'checkbox' ? checked : value }));
  }

  async function submitCertification(event) {
    event.preventDefault();
    await onCertification(new FormData(event.currentTarget));
    event.currentTarget.reset();
  }

  async function submitCar(event) {
    event.preventDefault();
    await onCreateCar({
      make: car.make,
      model: car.model,
      year: Number(car.year),
      category: car.category,
      location_city: car.location_city,
      location_country: car.location_country,
      pickup_address: car.pickup_address,
      daily_rate_cents: Math.round(Number(car.daily_rate) * 100),
      currency: 'MAD',
      seats: Number(car.seats),
      transmission: car.transmission,
      electric: car.electric,
      autonomy_score: Number(car.autonomy_score),
      image_url: car.image_url || null,
      description: car.description || null,
      availability_start: car.availability_start,
      availability_end: car.availability_end,
    });
    setCar(emptyCar);
  }

  return (
    <section className="workspace-grid">
      <div className="tool-panel">
        <div className="panel-heading"><FileUp size={20} /><h2>Legal certification</h2><span className={`status-pill ${certification?.status || 'missing'}`}>{certification?.status || 'missing'}</span></div>
        <form className="form-grid" onSubmit={submitCertification}>
          <label className="field"><BadgeCheck size={16} /><input name="document_name" placeholder="Document name" required /></label>
          <label className="field"><ShieldAlert size={16} /><input name="issuing_authority" placeholder="Issuing authority" required /></label>
          <label className="field"><Gauge size={16} /><input name="certificate_number" placeholder="Certificate number" required /></label>
          <label className="field file-field"><FileUp size={16} /><input name="file" type="file" accept="application/pdf,image/png,image/jpeg" /></label>
          <button className="primary-action" disabled={busy}><FileUp size={17} />Submit</button>
        </form>
      </div>

      <div className="tool-panel wide-panel">
        <div className="panel-heading"><CarFront size={20} /><h2>Fleet listing</h2></div>
        <form className="form-grid fleet-form" onSubmit={submitCar}>
          <label className="field"><CarFront size={16} /><input name="make" value={car.make} onChange={updateCar} placeholder="Make" required /></label>
          <label className="field"><CarFront size={16} /><input name="model" value={car.model} onChange={updateCar} placeholder="Model" required /></label>
          <label className="field"><Gauge size={16} /><input name="year" value={car.year} onChange={updateCar} type="number" min="1990" required /></label>
          <label className="field"><MapPin size={16} /><input name="location_city" value={car.location_city} onChange={updateCar} placeholder="City" required /></label>
          <label className="field"><MapPin size={16} /><input name="pickup_address" value={car.pickup_address} onChange={updateCar} placeholder="Pickup address" required /></label>
          <label className="field"><Gauge size={16} /><input name="daily_rate" value={car.daily_rate} onChange={updateCar} type="number" min="1" step="1" placeholder="Daily rate" required /></label>
          <label className="field"><CalendarDays size={16} /><input name="availability_start" value={car.availability_start} onChange={updateCar} type="date" required /></label>
          <label className="field"><CalendarDays size={16} /><input name="availability_end" value={car.availability_end} onChange={updateCar} type="date" required /></label>
          <label className="field"><Zap size={16} /><input name="autonomy_score" value={car.autonomy_score} onChange={updateCar} type="number" min="0" max="100" /></label>
          <label className="toggle-field"><input name="electric" checked={car.electric} onChange={updateCar} type="checkbox" /><Zap size={17} /><span>EV</span></label>
          <label className="field full-span"><input name="image_url" value={car.image_url} onChange={updateCar} placeholder="Image URL" /></label>
          <textarea className="full-span" name="description" value={car.description} onChange={updateCar} placeholder="Vehicle notes" />
          <button className="primary-action" disabled={busy || !verified}><Plus size={17} />Publish car</button>
        </form>
      </div>

      <div className="tool-panel wide-panel">
        <div className="panel-heading"><BadgeCheck size={20} /><h2>Published fleet</h2></div>
        <div className="fleet-list">
          {cars.length ? cars.map((item) => (
            <div className="fleet-row" key={item.id}>
              <span>{item.make} {item.model}</span>
              <span>{item.location_city}</span>
              <strong>{formatMoney(item.daily_rate_cents, item.currency)}</strong>
            </div>
          )) : <p>No cars listed yet.</p>}
        </div>
      </div>
    </section>
  );
}
