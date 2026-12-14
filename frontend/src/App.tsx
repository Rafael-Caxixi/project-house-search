import { useState, type FormEvent } from 'react'
import { useQuery } from '@tanstack/react-query'
import { ArrowRight, BedDouble, Building2, Heart, MapPin, Search, Sparkles, X } from 'lucide-react'
import {
  addFavorite, formatPrice, getCurrentUser, getFavorites, loginAccount, logoutAccount, registerAccount, removeFavorite, searchProperties,
  type AuthPayload, type SearchFilters,
} from './lib/api'

const initial: SearchFilters = { listingType: 'sale', city: 'São Paulo', state: 'SP', bedrooms: '' }
const examples = [
  { id: 'demo-a', title: 'Bright apartment with a generous balcony', listing_type: 'sale' as const, price_brl: '685000', city: 'São Paulo', state: 'SP', neighborhood: 'Vila Mariana', street: 'Rua Domingos de Morais', street_number: '1234', complement: 'Apto 82', postal_code: '04010-100', bedrooms: 2, bathrooms: 2, area_sqm: '78', image_url: 'https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1000&q=85' },
  { id: 'demo-b', title: 'Contemporary home surrounded by greenery', listing_type: 'sale' as const, price_brl: '1240000', city: 'São Paulo', state: 'SP', neighborhood: 'Alto de Pinheiros', street: 'Rua dos Macunis', street_number: '85', complement: 'Casa 2', postal_code: '05444-000', bedrooms: 3, bathrooms: 3, area_sqm: '142', image_url: 'https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?auto=format&fit=crop&w=1000&q=85' },
  { id: 'demo-c', title: 'Minimal apartment near everything', listing_type: 'sale' as const, price_brl: '520000', city: 'São Paulo', state: 'SP', neighborhood: 'Pinheiros', street: 'Rua dos Pinheiros', street_number: '450', complement: 'Apto 34', postal_code: '05422-001', bedrooms: 2, bathrooms: 1, area_sqm: '64', image_url: 'https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=85' },
]

export default function App() {
  const [filters, setFilters] = useState(initial)
  const [favoriteError, setFavoriteError] = useState('')
  const [authMode, setAuthMode] = useState<'login' | 'register' | null>(null)
  const [accountType, setAccountType] = useState<'individual' | 'company'>('individual')
  const [authForm, setAuthForm] = useState({ full_name: '', email: '', password: '', company_name: '' })
  const [authError, setAuthError] = useState('')
  const [authBusy, setAuthBusy] = useState(false)

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['properties', filters],
    queryFn: () => searchProperties(filters),
  })
  const { data: user, refetch: refetchUser } = useQuery({
    queryKey: ['auth', 'me'],
    queryFn: getCurrentUser,
    retry: false,
  })
  const { data: favoriteIds = [], refetch: refetchFavorites } = useQuery({
    queryKey: ['favorites', user?.id],
    queryFn: getFavorites,
    enabled: Boolean(user),
    retry: false,
  })
  const homes = isError ? examples : (data ?? [])
  const update = (key: keyof SearchFilters, value: string) => setFilters(old => ({ ...old, [key]: value }))

  async function submitAuth(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setAuthError('')
    setAuthBusy(true)
    try {
      if (authMode === 'register') {
        const payload: AuthPayload = {
          full_name: authForm.full_name,
          email: authForm.email,
          password: authForm.password,
          account_type: accountType,
          ...(accountType === 'company' ? { company_name: authForm.company_name } : {}),
        }
        await registerAccount(payload)
      } else {
        await loginAccount({ email: authForm.email, password: authForm.password })
      }
      await refetchUser()
      setAuthMode(null)
      setAuthForm({ full_name: '', email: '', password: '', company_name: '' })
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : 'Something went wrong')
    } finally {
      setAuthBusy(false)
    }
  }

  async function toggleFavorite(propertyId: string) {
    if (!user) {
      setAuthMode('register')
      return
    }
    setFavoriteError('')
    try {
      if (favoriteIds.includes(propertyId)) await removeFavorite(propertyId)
      else await addFavorite(propertyId)
      await refetchFavorites()
    } catch (error) {
      setFavoriteError(error instanceof Error ? error.message : 'Unable to update saved properties')
    }
  }

  async function signOut() {
    setAuthError('')
    try {
      await logoutAccount()
      await refetchUser()
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : 'Unable to sign out')
    }
  }

  return (
    <main>
      <header className="topbar">
        <a className="brand" href="#"><span className="brand-mark"><Building2 size={18} /></span> morada<span className="brand-dot">.</span></a>
        <nav><a href="#explore">Explore homes</a><a href="#how">How it works</a></nav>
        {user ? (
          <div className="account-actions"><span className="welcome-user">Hi, {user.full_name.split(' ')[0]}</span><button className="login-button" onClick={() => void signOut()}>Sign out</button></div>
        ) : (
          <div className="account-actions"><button className="text-button" onClick={() => setAuthMode('login')}>Sign in</button><button className="login-button" onClick={() => setAuthMode('register')}>Create account</button></div>
        )}
      </header>

      <section className="hero">
        <div className="hero-copy">
          <span className="eyebrow"><Sparkles size={14} /> A BETTER WAY TO FIND HOME</span>
          <h1>Find a place<br />to <em>belong.</em></h1>
          <p>Thoughtful spaces, trusted listings, and a simpler way to find your next chapter.</p>
        </div>
        <div className="hero-art" aria-hidden="true"><div className="sun" /><div className="window"><i /><i /><i /><i /></div><div className="plant">✳</div></div>
      </section>

      <section className="search-wrap" id="explore">
        <div className="tabs"><button className={filters.listingType === 'sale' ? 'active' : ''} onClick={() => update('listingType', 'sale')}>Buy</button><button className={filters.listingType === 'rent' ? 'active' : ''} onClick={() => update('listingType', 'rent')}>Rent</button></div>
        <div className="search-fields">
          <label><MapPin size={18} /><span><small>Location</small><input value={filters.city} onChange={event => update('city', event.target.value)} placeholder="City or neighborhood" /></span></label>
          <label><span><small>State</small><input value={filters.state} maxLength={2} onChange={event => update('state', event.target.value.toUpperCase())} placeholder="SP" /></span></label>
          <label><span><small>Bedrooms</small><select value={filters.bedrooms} onChange={event => update('bedrooms', event.target.value)}><option value="">Any</option><option value="1">1+</option><option value="2">2+</option><option value="3">3+</option><option value="4">4+</option></select></span></label>
          <button className="search-button" onClick={() => void refetch()}><Search size={17} /> Search homes</button>
        </div>
        <p className="search-foot">Brazil · Prices in BRL</p>
      </section>

      <section className="listings">
        <div className="section-heading"><div><span className="eyebrow">CURATED FOR YOU</span><h2>Places worth a closer look</h2><p>Explore homes that feel like they could be yours.</p></div><a href="#explore">View all homes <ArrowRight size={15} /></a></div>
        {favoriteError && <p className="notice" role="alert">{favoriteError}</p>}
        {isLoading && <p className="notice">Finding homes for you…</p>}
        {isError && <p className="notice">The property service is unavailable. Showing illustrative preview homes.</p>}
        <div className="grid">
          {homes.map(home => (
            <article className="card" key={home.id}>
              <div className="photo" style={{ backgroundImage: `url(${home.image_url || examples[0].image_url})` }}>
                <span>{home.listing_type === 'rent' ? 'FOR RENT' : 'FOR SALE'}</span>
                <button aria-label="Save property" className={favoriteIds.includes(home.id) ? 'saved' : ''} onClick={() => void toggleFavorite(home.id)}><Heart size={18} fill={favoriteIds.includes(home.id) ? 'currentColor' : 'none'} /></button>
              </div>
              <div className="details">
                <strong>{formatPrice(home.price_brl, home.listing_type)}</strong>
                <h3>{home.title}</h3>
                <p><MapPin size={13} />{[home.street, home.street_number, home.complement, home.neighborhood, home.city, home.state].filter(Boolean).join(', ')}{home.postal_code ? ` · CEP ${home.postal_code}` : ''}</p>
                <div className="meta"><span><BedDouble size={14} /> {home.bedrooms} beds</span><span>{home.bathrooms} baths</span><span>{home.area_sqm ?? '—'} m²</span></div>
              </div>
            </article>
          ))}
        </div>
        {!isLoading && !isError && data?.length === 0 && <p className="notice">No live listings match these filters yet.</p>}
      </section>

      <section className="how-section" id="how">
        <span className="eyebrow">A CLEARER WAY FORWARD</span>
        <h2>Find your next chapter.</h2>
        <div className="how-grid"><div><span>01</span><h3>Explore</h3><p>Search sale and rental listings by location and the details that matter to you.</p></div><div><span>02</span><h3>Compare</h3><p>Review property details, complete addresses and listing information in one place.</p></div><div><span>03</span><h3>Connect</h3><p>Continue to the real-estate company’s original listing to take the next step.</p></div></div>
      </section>

      <footer><a className="brand" href="#"><span className="brand-mark"><Building2 size={16} /></span> morada<span className="brand-dot">.</span></a><span>Made for finding your place in Brazil.</span><span>© 2026 Morada</span></footer>

      {authMode && (
        <div className="modal-backdrop" onMouseDown={event => { if (event.target === event.currentTarget) setAuthMode(null) }}>
          <section className="auth-modal" role="dialog" aria-modal="true" aria-labelledby="auth-title">
            <button className="modal-close" aria-label="Close" onClick={() => setAuthMode(null)}><X size={18} /></button>
            <span className="eyebrow">WELCOME TO MORADA</span>
            <h2 id="auth-title">{authMode === 'register' ? 'Create your account' : 'Welcome back'}</h2>
            <p>{authMode === 'register' ? 'Save your favorite places or manage your company listings.' : 'Sign in to continue to your Morada account.'}</p>
            <form onSubmit={event => void submitAuth(event)} className="auth-form">
              {authMode === 'register' && <label>Full name<input required minLength={2} maxLength={160} value={authForm.full_name} onChange={event => setAuthForm(old => ({ ...old, full_name: event.target.value }))} /></label>}
              <label>Email<input required type="email" autoComplete="email" value={authForm.email} onChange={event => setAuthForm(old => ({ ...old, email: event.target.value }))} /></label>
              <label>Password<input required type="password" minLength={authMode === 'register' ? 12 : 1} autoComplete={authMode === 'register' ? 'new-password' : 'current-password'} value={authForm.password} onChange={event => setAuthForm(old => ({ ...old, password: event.target.value }))} /></label>
              {authMode === 'register' && (
                <>
                  <div className="account-type"><button type="button" className={accountType === 'individual' ? 'selected' : ''} onClick={() => setAccountType('individual')}>Individual</button><button type="button" className={accountType === 'company' ? 'selected' : ''} onClick={() => setAccountType('company')}>Real-estate company</button></div>
                  {accountType === 'company' && <label>Company name<input required minLength={2} maxLength={160} value={authForm.company_name} onChange={event => setAuthForm(old => ({ ...old, company_name: event.target.value }))} /></label>}
                </>
              )}
              {authError && <p className="auth-error" role="alert">{authError}</p>}
              <button className="search-button auth-submit" type="submit" disabled={authBusy}>{authBusy ? 'Please wait…' : authMode === 'register' ? 'Create account' : 'Sign in'}</button>
            </form>
            <p className="auth-switch">{authMode === 'register' ? 'Already have an account?' : 'New to Morada?'} <button onClick={() => { setAuthError(''); setAuthMode(authMode === 'register' ? 'login' : 'register') }}>{authMode === 'register' ? 'Sign in' : 'Create an account'}</button></p>
          </section>
        </div>
      )}
    </main>
  )
}
