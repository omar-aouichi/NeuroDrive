import { CalendarClock, Camera, ClipboardCheck, CreditCard, FileText, Gauge, MapPin, RotateCcw, ShieldCheck } from 'lucide-react';
import { formatMoney } from '../api/client.js';

function pickupPayload(user) {
  return {
    photo_urls: ['/uploads/demo-pickup-front.jpg', '/uploads/demo-pickup-rear.jpg', '/uploads/demo-pickup-cabin.jpg'],
    fuel_level_percent: 82,
    mileage: 18420,
    checklist: { exterior: 'clean', tires: 'good', documents: 'present', fuel: 'documented' },
    condition_notes: 'Pickup inspection completed in app.',
    renter_signature: user?.full_name || 'Renter signature',
  };
}

function returnPayload(user) {
  return {
    photo_urls: ['/uploads/demo-return-front.jpg', '/uploads/demo-return-rear.jpg', '/uploads/demo-return-cabin.jpg'],
    fuel_level_percent: 78,
    mileage: 18740,
    checklist: { exterior: 'clear', interior: 'clean', fuel: 'slightly lower' },
    condition_notes: 'Return inspection completed in app.',
    owner_signature: user?.full_name || 'Owner signature',
    cleaning_fee_cents: 0,
    damage_fee_cents: 0,
    late_return_hours: 0,
    reported_problem: false,
  };
}

export function BookingsPanel({ bookings, user, onPay, onTripAction, busy }) {
  function canOwnerReady(booking) {
    return user?.role === 'owner' && booking.status === 'confirmed';
  }

  function canPickupStart(booking) {
    return user?.role === 'renter' && ['confirmed', 'owner_ready'].includes(booking.status);
  }

  function canPickupInspect(booking) {
    return user?.role === 'renter' && ['confirmed', 'owner_ready', 'pickup_started'].includes(booking.status) && !booking.pickup_status;
  }

  function canReturnStart(booking) {
    return ['owner', 'renter'].includes(user?.role) && booking.status === 'active';
  }

  function canReturnInspect(booking) {
    return ['owner', 'renter'].includes(user?.role) && ['active', 'return_started'].includes(booking.status) && !booking.return_status;
  }

  return (
    <section className="tool-panel page-panel trips-panel">
      <div className="panel-heading"><CalendarClock size={20} /><h2>Trips</h2></div>
      <div className="booking-list">
        {bookings.length ? bookings.map((booking) => (
          <article className="booking-row trip-row" key={booking.id}>
            <div>
              <strong>{booking.car ? `${booking.car.make} ${booking.car.model}` : `Booking #${booking.id}`}</strong>
              <span><MapPin size={14} />{booking.car?.location_city || 'Fleet hub'}</span>
              <span><ShieldCheck size={14} />Deposit {booking.deposit_status || 'pending'} · {booking.insurance_name || 'No extra insurance'}</span>
            </div>
            <div>
              <span>{booking.start_date} to {booking.end_date}</span>
              <strong>{formatMoney(booking.total_cents, booking.car?.currency || 'MAD')}</strong>
              {!!booking.extra_fee_cents && <span><Gauge size={14} />Extra {formatMoney(booking.extra_fee_cents, booking.car?.currency || 'MAD')}</span>}
            </div>
            <span className={`status-pill ${booking.status}`}>{booking.status}</span>
            <div className="trip-actions">
              {booking.status === 'pending' && <button className="secondary-action" disabled={busy} onClick={() => onPay(booking)}><CreditCard size={16} />Pay</button>}
              {canOwnerReady(booking) && <button className="secondary-action" disabled={busy} onClick={() => onTripAction('ownerReady', booking)}><ClipboardCheck size={16} />Ready</button>}
              {canPickupStart(booking) && <button className="secondary-action" disabled={busy} onClick={() => onTripAction('pickupStart', booking)}><Camera size={16} />Pickup</button>}
              {canPickupInspect(booking) && <button className="secondary-action" disabled={busy} onClick={() => onTripAction('pickupInspection', booking, pickupPayload(user))}><ClipboardCheck size={16} />Inspect</button>}
              {canReturnStart(booking) && <button className="secondary-action" disabled={busy} onClick={() => onTripAction('returnStart', booking)}><RotateCcw size={16} />Return</button>}
              {canReturnInspect(booking) && <button className="secondary-action" disabled={busy} onClick={() => onTripAction('returnInspection', booking, returnPayload(user))}><ClipboardCheck size={16} />Close</button>}
              <button className="secondary-action" disabled={busy} onClick={() => onTripAction('contract', booking)}><FileText size={16} />Contract</button>
            </div>
          </article>
        )) : <p>No trips yet.</p>}
      </div>
    </section>
  );
}
