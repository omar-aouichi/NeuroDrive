import { CalendarCheck, CreditCard, MessageSquare, Star, X } from 'lucide-react';
import { useMemo, useState } from 'react';
import { formatMoney } from '../api/client.js';

function daysBetween(start, end) {
  if (!start || !end) return 0;
  const startDate = new Date(`${start}T00:00:00`);
  const endDate = new Date(`${end}T00:00:00`);
  const diff = Math.round((endDate - startDate) / 86400000) + 1;
  return diff > 0 ? diff : 0;
}

export function BookingPanel({ car, user, filters, bookings, reviews, onBook, onReview, onClose, busy }) {
  const [dates, setDates] = useState({ start_date: filters.available_from || '', end_date: filters.available_to || '' });
  const [review, setReview] = useState({ rating: 5, comment: '' });
  const days = daysBetween(dates.start_date, dates.end_date);
  const total = days * (car?.daily_rate_cents || 0);
  const eligibleBooking = useMemo(
    () => bookings.find((booking) => booking.car_id === car?.id && ['confirmed', 'completed'].includes(booking.status)),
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
    await onBook(car, dates);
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
      <form className="booking-form" onSubmit={submitBooking}>
        <label className="field"><CalendarCheck size={16} /><input type="date" value={dates.start_date} onChange={(event) => setDates({ ...dates, start_date: event.target.value })} required /></label>
        <label className="field"><CalendarCheck size={16} /><input type="date" value={dates.end_date} onChange={(event) => setDates({ ...dates, end_date: event.target.value })} required /></label>
        <div className="payment-preview">
          <span>{days || 0} days</span>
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
