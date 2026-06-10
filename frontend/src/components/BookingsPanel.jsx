import { CalendarClock, CreditCard, MapPin } from 'lucide-react';
import { formatMoney } from '../api/client.js';

export function BookingsPanel({ bookings, onPay, busy }) {
  return (
    <section className="tool-panel page-panel">
      <div className="panel-heading"><CalendarClock size={20} /><h2>Trips</h2></div>
      <div className="booking-list">
        {bookings.length ? bookings.map((booking) => (
          <article className="booking-row" key={booking.id}>
            <div>
              <strong>{booking.car ? `${booking.car.make} ${booking.car.model}` : `Booking #${booking.id}`}</strong>
              <span><MapPin size={14} />{booking.car?.location_city || 'Fleet hub'}</span>
            </div>
            <div>
              <span>{booking.start_date} to {booking.end_date}</span>
              <strong>{formatMoney(booking.total_cents, booking.car?.currency || 'USD')}</strong>
            </div>
            <span className={`status-pill ${booking.status}`}>{booking.status}</span>
            {booking.status === 'pending' && <button className="secondary-action" disabled={busy} onClick={() => onPay(booking)}><CreditCard size={16} />Pay</button>}
          </article>
        )) : <p>No trips yet.</p>}
      </div>
    </section>
  );
}
