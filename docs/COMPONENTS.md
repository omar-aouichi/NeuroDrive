# Frontend Component Reference

The frontend lives in `frontend/src` and is built with React, Vite, plain CSS, and `lucide-react` icons.

## Application Shell

### `App.jsx`

Owns top-level state and workflow orchestration:

- Loads searchable cars from `/api/cars`.
- Falls back to `data/demoCars.js` when the backend is unavailable.
- Manages selected vehicle, booking panel, notices, owner certification, owner cars, trips, and reviews.
- Routes between app views through local state: `index`, `auth`, `renter`, `owner`, `admin`, `intelligence`, `bookings`, and `profile`.
- Sends signed-out users to the public index page, then through the dedicated auth page before they can continue into role pages.
- Converts frontend daily price input into backend cents query params.

### `context/AuthContext.jsx`

Provides auth state and actions:

- Persists the JWT in `localStorage` as `neurodrive_token`.
- Hydrates the profile from `/api/auth/me`.
- Exposes `login`, `register`, `logout`, and `updateProfile`.

### `api/client.js`

Central API wrapper:

- Adds JSON headers automatically.
- Sends bearer tokens when available.
- Supports `FormData` for legal certification uploads.
- Normalizes API error messages.
- Exports `formatMoney` for display consistency.

## Navigation and Auth

### `components/PublicIndex.jsx`

Public landing page for visitors who have not signed in:

- Uses the generated AI mobility hero image as the first-viewport background.
- Shows preview cars, city coverage, and verified owners.
- Sends renter, owner, and admin calls to action to the dedicated auth page.
- Keeps the marketplace browsable as a preview while protected workflows remain gated by login.

### `components/AuthPage.jsx`

Dedicated login and registration page:

- Supports renter and owner registration.
- Supports admin login without exposing admin registration in the UI.
- Returns each successful user to their role home page.
- Uses `AuthContext` actions and shows API validation errors inline.

### `components/NavBar.jsx`

Responsive top navigation with icon-first controls:

- Renter accounts see `Browse`, `AI`, `Trips`, and `Profile`.
- Owner accounts see `Fleet`, `AI`, `Bookings`, and `Profile`.
- Admin accounts see `Admin`, `AI`, `Bookings`, and `Profile`.
- Shows current role and sign-out control for authenticated users.

### `components/NeonLogo.jsx`

Small brand mark used by the navigation bar.

## Marketplace Search

### `components/SearchPanel.jsx`

Search form displayed in the first viewport:

- Text input that searches city, country, pickup address, make, model, category, or owner name.
- Start and end date controls.
- EV-only toggle.
- Maximum daily price input.
- Calls `onSearch(filters)` on submit.

### `components/CarCard.jsx`

Repeated inventory card:

- Vehicle image, make, model, year, category.
- Location, seats, powertrain, owner certification state.
- Review summary and daily price.
- Match/autonomy score badge.
- Reserve button that selects the vehicle.

### `components/BookingPanel.jsx`

Sticky reservation panel for the selected car:

- Date range controls.
- Total price preview.
- Book-and-pay action.
- Recent reviews.
- Review form for renters with a confirmed/completed booking for the selected car.

## Owner Workflow

### `components/OwnerConsole.jsx`

Owner operations surface:

- Legal certification upload form using `multipart/form-data`.
- Fleet listing form with location, availability, pricing, EV flag, image, and vehicle notes.
- Publish button is disabled until the loaded certification status is `verified`.
- Published fleet list for the current owner.

## Trip and Profile Workflow

### `components/BookingsPanel.jsx`

Lists renter trips or owner fleet bookings, depending on role:

- Car name, location, date range, total, status.
- Payment button for pending renter bookings.

### `components/ProfilePanel.jsx`

Profile edit form:

- Full name, phone, avatar URL, and bio.
- Calls `/api/auth/me` with `PATCH`.

## Styling and Assets

### `styles.css`

Defines the visual system:

- Futuristic dark surface with cyan, green, magenta, and amber accents.
- Responsive grid layouts for hero search, car cards, owner tools, and trip lists.
- CSS grid scan animation over the generated hero image.
- Stable dimensions for cards, controls, toolbar buttons, and panels.

### `assets/ai-mobility-hero.png`

Project-local generated raster asset used as the first-viewport hero background.

Generation prompt summary: cinematic futuristic electric car marketplace scene, smart-city mobility hub, abstract AI route overlays, negative space for UI, no logos or readable text.


## Enterprise Consoles

### `components/AdminConsole.jsx`

Super admin operations surface backed by `/api/enterprise/admin/*` endpoints:

- Platform metrics.
- User list.
- Fraud signals.
- Coupon creation and list.
- Booking-status analytics bars.
- Audit trail.
- Framer Motion entrance animation.

### `components/IntelligenceConsole.jsx`

Authenticated user command surface backed by `/api/enterprise/*` endpoints:

- AI vehicle recommendations.
- Wallet balance and reward points.
- KYC cases and KYC submission.
- Owner analytics for owner accounts.
- Support ticket creation and list.
- Framer Motion entrance animation.
