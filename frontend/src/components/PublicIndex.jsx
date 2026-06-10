import { ArrowRight, Building2, CarFront, Command, MapPinned, ShieldCheck, Sparkles, UserRound } from 'lucide-react';
import heroImage from '../assets/ai-mobility-hero.png';
import { formatMoney } from '../api/client.js';
import { NeonLogo } from './NeonLogo.jsx';

export function PublicIndex({ cars, cities, owners, onAuth }) {
  const featuredCars = cars.slice(0, 6);
  const cityPreview = cities.slice(0, 8);
  const ownerPreview = owners.slice(0, 6);

  return (
    <div className="public-page">
      <header className="public-topbar">
        <button className="logo-button" title="NeuroDrive"><NeonLogo /></button>
        <div className="public-actions">
          <button className="secondary-action" onClick={() => onAuth('renter', 'login')}><UserRound size={17} />Sign in</button>
          <button className="primary-action compact" onClick={() => onAuth('renter', 'register')}><ArrowRight size={17} />Get started</button>
        </div>
      </header>

      <section className="public-hero">
        <img src={heroImage} alt="Futuristic electric car marketplace" />
        <div className="public-hero-copy">
          <span className="eyebrow"><Sparkles size={16} /> AI mobility marketplace</span>
          <h1>Rent verified cars across Morocco.</h1>
          <p>Explore premium owners, live city inventory, secure checkout, KYC-backed trust, and AI-assisted vehicle matching.</p>
          <div className="public-cta-row">
            <button className="primary-action" onClick={() => onAuth('renter', 'register')}><CarFront size={18} />Continue as renter</button>
            <button className="secondary-action" onClick={() => onAuth('owner', 'register')}><Building2 size={18} />List your fleet</button>
            <button className="secondary-action" onClick={() => onAuth('admin', 'login')}><Command size={18} />Admin portal</button>
          </div>
        </div>
        <div className="public-hero-stats">
          <span><strong>{cars.length}</strong> cars</span>
          <span><strong>{cities.length}</strong> cities</span>
          <span><strong>{owners.length}</strong> owners</span>
        </div>
      </section>

      <main className="public-main">
        <section className="public-section">
          <div className="section-head">
            <div>
              <span className="eyebrow">Featured inventory</span>
              <h2>Popular cars waiting behind sign-in</h2>
            </div>
            <button className="secondary-action" onClick={() => onAuth('renter', 'login')}>Browse all</button>
          </div>
          <div className="public-car-grid">
            {featuredCars.map((car) => (
              <article className="public-car-card" key={car.id}>
                <div className="public-car-media">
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
                </div>
                <div>
                  <strong>{car.make} {car.model}</strong>
                  <span>{car.location_city} - {car.owner_name}</span>
                  <small>{formatMoney(car.daily_rate_cents, car.currency)} / day</small>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="public-section public-split">
          <div>
            <div className="section-head compact-head">
              <div>
                <span className="eyebrow">Cities</span>
                <h2>Coverage map</h2>
              </div>
            </div>
            <div className="public-city-list">
              {cityPreview.map((city) => (
                <button key={city.name} onClick={() => onAuth('renter', 'login')}>
                  <MapPinned size={17} />
                  <span>{city.name}</span>
                  <strong>{city.vehicles} cars</strong>
                </button>
              ))}
            </div>
          </div>
          <div>
            <div className="section-head compact-head">
              <div>
                <span className="eyebrow">Owners</span>
                <h2>Verified fleet partners</h2>
              </div>
            </div>
            <div className="public-owner-list">
              {ownerPreview.map((owner) => (
                <article key={owner.id}>
                  <span className="owner-avatar">{owner.name.slice(0, 2).toUpperCase()}</span>
                  <div>
                    <strong>{owner.name}</strong>
                    <small>{owner.city} - {owner.specialty}</small>
                  </div>
                  <ShieldCheck size={17} />
                </article>
              ))}
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
