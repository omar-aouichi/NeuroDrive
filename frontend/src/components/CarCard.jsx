import { BatteryCharging, CalendarRange, MapPin, ShieldCheck, Star, UsersRound } from 'lucide-react';
import { formatMoney } from '../api/client.js';

export function CarCard({ car, active, onSelect }) {
  return (
    <article className={active ? 'car-card active' : 'car-card'}>
      <button className="car-image-button" onClick={() => onSelect(car)} title={`${car.make} ${car.model}`}>
        {car.image_url && (
          <img
            src={car.image_url}
            alt={`${car.make} ${car.model}`}
            onError={(event) => {
              event.currentTarget.hidden = true;
              event.currentTarget.nextElementSibling.hidden = false;
            }}
          />
        )}
        <span className="image-fallback" hidden={Boolean(car.image_url)}>{car.make} {car.model}</span>
      </button>
      <div className="car-body">
        <div className="car-title-row">
          <div>
            <h3>{car.make} {car.model}</h3>
            <p>{car.year} - {car.category}</p>
          </div>
          <span className="score-ring">{car.autonomy_score}</span>
        </div>
        <div className="car-meta">
          <span><MapPin size={15} />{car.location_city}</span>
          <span><UsersRound size={15} />{car.seats}</span>
          <span><BatteryCharging size={15} />{car.electric ? 'EV' : 'Fuel'}</span>
        </div>
        <p className="car-description">{car.description}</p>
        <div className="car-signal-row">
          <span><ShieldCheck size={15} />{car.certification_status}</span>
          <span><Star size={15} />{car.average_rating || 'New'} ({car.review_count})</span>
        </div>
        <div className="car-bottom">
          <span className="availability"><CalendarRange size={15} />{car.availability_start} to {car.availability_end}</span>
          <strong>{formatMoney(car.daily_rate_cents, car.currency)} / day</strong>
        </div>
        <button className="secondary-action" onClick={() => onSelect(car)}>Reserve</button>
      </div>
    </article>
  );
}
