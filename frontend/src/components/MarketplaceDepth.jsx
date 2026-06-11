import { Building2, MapPinned, Star, TrendingUp } from 'lucide-react';
import { formatMoney } from '../api/client.js';

export function MarketplaceDepth({ cars, cities, owners, onCitySelect }) {
  const cityStats = cities.length
    ? cities.map((city) => ({
        ...city,
        vehicles: cars.filter((car) => car.location_city === city.name).length || city.vehicles,
        avgRate: cars.filter((car) => car.location_city === city.name).length
          ? Math.round(cars.filter((car) => car.location_city === city.name).reduce((sum, car) => sum + car.daily_rate_cents, 0) / cars.filter((car) => car.location_city === city.name).length)
          : city.avgRate,
      }))
    : [];

  const ownerStats = owners.length
    ? owners.map((owner) => ({
        ...owner,
        vehicles: cars.filter((car) => car.owner_name === owner.name).length || owner.vehicles,
      }))
    : [];

  return (
    <section className="market-depth">
      <div className="section-head">
        <div>
          <span className="eyebrow">Marketplace depth</span>
          <h2>City coverage and verified owners</h2>
        </div>
        <span className="count-pill">{cityStats.length} cities</span>
      </div>

      <div className="city-market-grid">
        {cityStats.slice(0, 12).map((city) => (
          <button className="city-market-card" key={city.name} onClick={() => onCitySelect(city.name)} title={`Search ${city.name}`}>
            <MapPinned size={20} />
            <strong>{city.name}</strong>
            <span>{city.vehicles} vehicles</span>
            <small>{formatMoney(city.avgRate, 'MAD')} avg/day</small>
          </button>
        ))}
      </div>

      <div className="owner-network">
        <div className="panel-heading"><Building2 size={20} /><h2>Owner network</h2></div>
        <div className="owner-network-grid">
          {ownerStats.slice(0, 10).map((owner) => (
            <article className="owner-network-card" key={owner.id}>
              <div className="owner-avatar">{owner.name.slice(0, 2).toUpperCase()}</div>
              <div>
                <strong>{owner.name}</strong>
                <span>{owner.city} - {owner.specialty}</span>
              </div>
              <div className="owner-kpis">
                <span><TrendingUp size={14} />{owner.vehicles} cars</span>
                <span><Star size={14} />{owner.rating}</span>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
