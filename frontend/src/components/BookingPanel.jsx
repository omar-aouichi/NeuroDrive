import { CalendarCheck, CreditCard, GitCompare, Heart, MessageSquare, ShieldCheck, Star, Truck, X } from 'lucide-react';
import { useMemo, useState } from 'react';
import { formatMoney } from '../api/client.js';

function daysBetween(start, end) {
  if (!start || !end) return 0;
  const startDate = new Date(`${start}T00:00:00`);
  const endDate = new Date(`${end}T00:00:00`);
  const diff = Math.round((endDate - startDate) / 86400000) + 1;
  return diff > 0 ? diff : 0;
}

function deliveryFee(distanceKm) {
  const value = Number(distanceKm || 0);
  return value > 0 ? Math.round(1000 + Math.min(value, 100) * 450) : 0;
}

function depositEstimate(car) {
  if (!car) return 0;
  return Math.max(car.daily_rate_cents * 3, 250000);
}

export function BookingPanel({ car, user, filters, bookings, reviews, insuranceProducts = [], onBook, onReview, onClose, onFavorite, onCompare, busy }) {
  const [dates, setDates] = useState({ start_date: filters.available_from || '', end_date: filters.available_to || '' });
  const [selectedInsuranceId, setSelectedInsuranceId] = useState('');
  const [deliveryDistance, setDeliveryDistance] = useState('');
  const [review, setReview] = useState({ rating: 5, comment: '' });
  const days = daysBetween(dates.start_date, dates.end_date);
  const insurance = insuranceProducts.find((item) => String(item.id) === String(selectedInsuranceId));
  const baseTotal = days * (car?.daily_rate_cents || 0);
  const insuranceTotal = days * (insurance?.daily_rate_cents || 0);
  const deliveryTotal = deliveryFee(deliveryDistance);
  const total = baseTotal + insuranceTotal + deliveryTotal;
  const eligibleBooking = useMemo(
    () => bookings.find((booking) => booking.car_id === car?.id && ['confirmed', 'completed', 'active'].includes(booking.status)),
    [bookings, car?.id],
  );

  if (!car) {
    return (
      <aside className="booking-panel standby">
        <span className="eyebrow">Market signal</span>
        <h2>Verified fleet inventory</h2>
        <div className="metric-grid">
          <span><strong>96</strong> top match</span>
          <span><strong>24/7</strong> checkout</span>
          <span><strong>4.8</strong> review mean</span>
        </div>
      </aside>
    );
  }

  async function submitBooking(event) {
    event.preventDefault();
    await onBook(car, {
      ...dates,
      insurance_product_id: selectedInsuranceId ? Number(selectedInsuranceId) : null,
      pickup_location_type: deliveryDistance ? 'delivery' : 'owner_location',
      delivery_distance_km: deliveryDistance ? Number(deliveryDistance) : null,
    });
  }

  async function submitReview(event) {
    event.preventDefault();
    if (!eligibleBooking) return;
    await onReview({ booking_id: eligibleBooking.id, rating: Number(review.rating), comment: review.comment });
    setReview({ rating: 5, comment: '' });
  }

  return (
    <aside className="booking-panel">
      <button className="icon-button panel-close" onClick={onClose} title="Close"><X size={18} /></button>
      <span className="eyebrow">Selected vehicle</span>
      <h2>{car.make} {car.model}</h2>
      <p className="panel-location">{car.pickup_address}</p>
      <div className="quick-actions">
        <button className="secondary-action" type="button" onClick={() => onFavorite?.(car)} disabled={busy || user?.role !== 'renter'}><Heart size={16} />Favorite</button>
        <button className="secondary-action" type="button" onClick={() => onCompare?.(car)} disabled={busy}><GitCompare size={16} />Compare</button>
      </div>
      <form className="booking-form" onSubmit={submitBooking}>
        <label className="field"><CalendarCheck size={16} /><input type="date" value={dates.start_date} onChange={(event) => setDates({ ...dates, start_date: event.target.value })} required /></label>
        <label className="field"><CalendarCheck size={16} /><input type="date" value={dates.end_date} onChange={(event) => setDates({ ...dates, end_date: event.target.value })} required /></label>
        <label className="field"><ShieldCheck size={16} />
          <select value={selectedInsuranceId} onChange={(event) => setSelectedInsuranceId(event.target.value)} aria-label="Insurance option">
            <option value="">No extra insurance</option>
            {insuranceProducts.map((item) => <option value={item.id} key={item.id}>{item.name} + {formatMoney(item.daily_rate_cents, item.currency)}/day</option>)}
          </select>
        </label>
        <label className="field"><Truck size={16} /><input type="number" min="0" step="1" value={deliveryDistance} onChange={(event) => setDeliveryDistance(event.target.value)} placeholder="Delivery km" /></label>
        <div className="payment-preview stacked-preview">
          <span>{days || 0} days</span>
          <span>Deposit hold {formatMoney(depositEstimate(car), car.currency)}</span>
          <strong>{formatMoney(total, car.currency)}</strong>
        </div>
        <button className="primary-action" disabled={busy || (user && user.role !== 'renter')}><CreditCard size={18} />Book and pay</button>
      </form>
      <section className="review-strip" aria-label="Reviews">
        <div className="section-mini-head"><MessageSquare size={17} /><strong>Reviews</strong></div>
        {reviews.length ? reviews.slice(0, 3).map((item) => (
          <p key={item.id}><Star size={14} /> {item.rating}/5 - {item.comment}</p>
        )) : <p>No reviews yet.</p>}
      </section>
      {eligibleBooking && (
        <form className="review-form" onSubmit={submitReview}>
          <select value={review.rating} onChange={(event) => setReview({ ...review, rating: event.target.value })} aria-label="Rating">
            {[5, 4, 3, 2, 1].map((value) => <option key={value} value={value}>{value} stars</option>)}
          </select>
          <textarea value={review.comment} onChange={(event) => setReview({ ...review, comment: event.target.value })} placeholder="Review" minLength="4" required />
          <button className="secondary-action"><Star size={16} />Post review</button>
        </form>
      )}
    </aside>
  );
}
