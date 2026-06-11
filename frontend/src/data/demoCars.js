const iso = (daysFromNow) => {
  const date = new Date();
  date.setDate(date.getDate() + daysFromNow);
  return date.toISOString().slice(0, 10);
};

const owners = [
  'Aya Fleetworks', 'Atlas Motion', 'Sahara Drive Collective', 'Coastal EV Rentals', 'Imperial Fleet Co',
  'Northline Mobility', 'Medina Microfleet', 'Oasis Roadcars', 'Peak Atlas Rentals', 'Swift Urban Fleet',
];

const cities = [
  ['Casablanca', 'Casa Voyageurs Mobility Hub'], ['Rabat', 'Agdal Station Smart Lot'], ['Marrakech', 'Menara Airport Premium Gate'],
  ['Tangier', 'Tanger Ville Marina Pickup'], ['Fes', 'Fes Medina Rail Forecourt'], ['Agadir', 'Agadir Marina Mobility Desk'],
  ['Oujda', 'Oujda Angads Airport Lot'], ['Meknes', 'Meknes Central Station'], ['Tetouan', 'Tetouan Smart Parking North'],
  ['Essaouira', 'Essaouira Coastal Pickup'], ['Dakhla', 'Dakhla Lagoon Travel Hub'], ['Kenitra', 'Kenitra High-Speed Rail Lot'],
];

const templates = [
  ['Tesla', 'Model 3 Long Range', 2025, 'electric sedan', 8900, 5, 'automatic', true, 96, 'Long-range EV with quiet cabin, smart routing, and premium driver assist.'],
  ['Hyundai', 'Ioniq 6', 2025, 'streamliner', 7600, 5, 'automatic', true, 92, 'Aerodynamic electric sedan with excellent highway comfort.'],
  ['BMW', 'iX xDrive50', 2026, 'electric SUV', 14200, 5, 'automatic', true, 89, 'Silent high-clearance SUV with panoramic cabin and premium finish.'],
  ['Mercedes-Benz', 'EQE 350+', 2025, 'executive EV', 13800, 5, 'automatic', true, 91, 'Executive electric sedan for business travel and airport transfers.'],
  ['Renault', 'Clio E-Tech', 2024, 'hybrid compact', 4200, 5, 'automatic', false, 77, 'Compact hybrid with low fuel use and easy city parking.'],
  ['Dacia', 'Duster 4x2', 2024, 'crossover', 5100, 5, 'manual', false, 73, 'Practical crossover for city, beach, and mountain day trips.'],
  ['Toyota', 'RAV4 Hybrid', 2025, 'hybrid SUV', 7200, 5, 'automatic', false, 84, 'Fuel-efficient family SUV with large luggage space.'],
  ['Peugeot', '3008 GT', 2024, 'compact SUV', 6500, 5, 'automatic', false, 81, 'Comfortable SUV with digital cockpit and smooth handling.'],
  ['Volkswagen', 'Golf 8', 2024, 'hatchback', 5600, 5, 'automatic', false, 79, 'Polished hatchback for urban and intercity rentals.'],
  ['Kia', 'EV6', 2025, 'electric crossover', 9800, 5, 'automatic', true, 93, 'Fast-charging electric crossover with generous cabin space.'],
  ['Nissan', 'Qashqai e-Power', 2025, 'hybrid crossover', 6100, 5, 'automatic', false, 82, 'Efficient crossover for families and business travelers.'],
  ['Citroen', 'C4 X', 2024, 'comfort sedan', 4900, 5, 'automatic', false, 78, 'Soft-riding sedan with generous trunk and relaxed highway feel.'],
  ['Audi', 'Q4 e-tron', 2025, 'electric SUV', 11600, 5, 'automatic', true, 90, 'Premium electric SUV with precise cabin technology.'],
  ['Ford', 'Tourneo Custom', 2024, 'people carrier', 9300, 8, 'automatic', false, 76, 'Spacious van for groups, events, and airport transfers.'],
  ['Jeep', 'Compass 4xe', 2025, 'plug-in SUV', 8700, 5, 'automatic', false, 83, 'Plug-in SUV for coastal trips and mountain roads.'],
  ['Volvo', 'EX30', 2025, 'electric compact SUV', 9400, 5, 'automatic', true, 94, 'Compact electric SUV with strong safety profile.'],
];

const carPhotoUrls = [
  'https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1494976388531-d1058494cdd8?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1511919884226-fd3cad34687c?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1542362567-b07e54358753?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1549924231-f129b911e442?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1532581140115-3e355d1ed1de?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1525609004556-c46c7d6cf023?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1517524008697-84bbe3c3fd98?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1553440569-bcc63803a83d?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1541443131876-44b03de101c5?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1541899481282-d53bffe3c35d?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1503736334956-4c8f8e92946d?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1550355291-bbee04a92027?auto=format&fit=crop&w=1200&q=80',
  'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?auto=format&fit=crop&w=1200&q=80',
];

const carImageUrl = (index) => carPhotoUrls[index % carPhotoUrls.length];


export const demoCars = Array.from({ length: 48 }, (_, index) => {
  const [make, model, year, category, rate, seats, transmission, electric, score, description] = templates[index % templates.length];
  const [city, hub] = cities[index % cities.length];
  return {
    id: 900 + index,
    owner_id: (index % owners.length) + 1,
    make,
    model,
    year,
    category,
    location_city: city,
    location_country: 'Morocco',
    pickup_address: `${hub} - Bay ${(index % 9) + 1}`,
    daily_rate_cents: rate + (index % 5) * 350,
    currency: 'MAD',
    seats,
    transmission,
    electric,
    autonomy_score: Math.max(68, Math.min(99, score - (index % 7) + (index % 4))),
    image_url: carImageUrl(index),
    description,
    availability_start: iso(-2),
    availability_end: iso(90 + (index % 45)),
    is_active: true,
    created_at: new Date().toISOString(),
    owner_name: owners[index % owners.length],
    certification_status: 'verified',
    average_rating: Number((4.3 + (index % 7) / 10).toFixed(1)),
    review_count: 12 + (index % 34),
  };
});

export const demoCities = cities.map(([name, hub], index) => ({
  name,
  hub,
  vehicles: demoCars.filter((car) => car.location_city === name).length,
  owners: 2 + (index % 5),
  avgRate: Math.round(demoCars.filter((car) => car.location_city === name).reduce((sum, car) => sum + car.daily_rate_cents, 0) / Math.max(1, demoCars.filter((car) => car.location_city === name).length)),
}));

export const demoOwners = owners.map((name, index) => ({
  id: index + 1,
  name,
  city: cities[index % cities.length][0],
  vehicles: demoCars.filter((car) => car.owner_name === name).length,
  rating: Number((4.5 + (index % 5) / 10).toFixed(1)),
  specialty: ['Electric fleet', 'SUV routes', 'Airport delivery', 'Executive cars', 'Budget city cars'][index % 5],
}));

export const demoReviews = [
  { id: 1, car_id: 900, booking_id: 1, reviewer_id: 4, rating: 5, comment: 'Pickup was fast, the car was spotless, and the range estimate was exact.', created_at: new Date().toISOString(), reviewer_name: 'Nadia' },
  { id: 2, car_id: 900, booking_id: 2, reviewer_id: 5, rating: 5, comment: 'Great motorway comfort and no surprises at checkout.', created_at: new Date().toISOString(), reviewer_name: 'Samir' },
  { id: 3, car_id: 901, booking_id: 3, reviewer_id: 6, rating: 4, comment: 'Owner answered quickly and the vehicle felt very well maintained.', created_at: new Date().toISOString(), reviewer_name: 'Leila' },
];
