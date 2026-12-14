import { useState } from 'react'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { afterEach, expect, test, vi } from 'vitest'
import { HomeCard } from './components/HomeCard'
import { Offers } from './components/Offers'
import { SearchBar } from './components/SearchBar'
import type { HomeDetail, HomeSummary } from './lib/api'
import { Filters } from './components/Filters'
import { parseDecimal, toInput } from './lib/format'
import { readListing } from './lib/listing'
import { emptySearch, fromPageParams, toApiParams, toPageUrl, type Search } from './lib/searchParams'

afterEach(() => { cleanup(); vi.unstubAllGlobals() })

const home: HomeSummary = {
  id: 'a1', home_key: 'k1', title: 'Casa térrea', listing_type: 'sale', property_type: 'house', state: 'SP', city: 'São Paulo',
  neighborhood: 'Pinheiros', street: 'Rua A', street_number: '10', complement: null, postal_code: '05422-001',
  bedrooms: 1, bathrooms: 2, parking_spaces: 0, area_sqm: '64.00', image_url: 'https://fotos.example/1.jpg', image_urls: [],
  min_price_brl: '520000.00', max_price_brl: '520000.00', offer_count: 1, company_count: 1, company_name: 'Alfa',
}
const offer = (id: string, price: string, condo: string | null = null) =>
  ({ id, company_name: id, price_brl: price, condo_fee_brl: condo, iptu_yearly_brl: null })
const detail = (...offers: HomeDetail['offers']): HomeDetail => ({ ...home, description: '', offers })

const card = (changes: Partial<HomeSummary> = {}) =>
  render(<MemoryRouter><HomeCard home={{ ...home, ...changes }} saved={false} onToggleSaved={() => {}} /></MemoryRouter>)

test('a home with one agency is shown as a plain listing', () => {
  card()
  expect(screen.getByText('Alfa')).toBeTruthy()
  expect(screen.getByText('Ver imóvel')).toBeTruthy()
  expect(screen.getByText('64 m² · 1 quarto · 2 banheiros')).toBeTruthy()
  expect(screen.queryByText(/a partir de|comparar|imobiliárias/i)).toBeNull()
})

test('a home with three agencies is shown as a comparison', () => {
  card({ company_count: 3, offer_count: 3, company_name: null, max_price_brl: '560000.00' })
  expect(screen.getByText('A partir de')).toBeTruthy()
  expect(screen.getByText('3 imobiliárias anunciam')).toBeTruthy()
  expect(screen.getByText('Comparar ofertas')).toBeTruthy()
  expect(screen.getByText(/Diferença de R\$\s?40\.000/)).toBeTruthy()
})

test('a broken photo becomes a neutral space', () => {
  const { container } = card()
  fireEvent.error(container.querySelector('img')!)
  expect(container.querySelector('img')).toBeNull()
  expect(screen.getByText('Sem foto')).toBeTruthy()
})

test('only the cheapest offer is marked, and missing fees are never zero', () => {
  render(<Offers home={detail(offer('Beta', '500000.00'), offer('Alfa', '540000.00', '0.00'))} />)
  expect(screen.getAllByText('Menor preço')).toHaveLength(1)
  expect(screen.getByText(/R\$\s?40\.000 a mais/)).toBeTruthy()
  expect(screen.getByText('Condomínio não informado · IPTU anual não informado')).toBeTruthy()
  expect(screen.getByText(/Condomínio R\$\s?0 ·/)).toBeTruthy()
})

test.each([
  ['a single offer', [offer('Alfa', '500000.00')]],
  ['offers with equal prices', [offer('Alfa', '500000.00'), offer('Beta', '500000.00')]],
])('%s has no lowest price to point out', (_, offers) => {
  render(<Offers home={detail(...offers)} />)
  expect(screen.queryByText('Menor preço')).toBeNull()
})

test.each<Search>([
  emptySearch,
  { ...emptySearch, listingType: 'rent', text: 'São & João', propertyType: 'studio', bedrooms: '3', page: 4 },
  { ...emptySearch, minPrice: '300000', maxPrice: '900000.50', bathrooms: '2', parking: '1', minArea: '40', maxArea: '90', sort: 'price_asc' },
  { ...emptySearch, place: { city: 'São Paulo', state: 'SP', neighborhood: 'Vila Mariana' } },
])('a search survives the round trip through the page address', search => {
  expect(fromPageParams(new URL(toPageUrl(search), 'http://x').searchParams)).toEqual(search)
})

test('inverted limits are swapped instead of finding nothing', () => {
  const search = fromPageParams(new URLSearchParams('preco_min=900&preco_max=500&area_min=abc&area_max=80'))
  expect([search.minPrice, search.maxPrice, search.minArea, search.maxArea]).toEqual(['500', '900', '', '80'])
})

test.each([
  ['1.250.000,00', '1250000.00'], ['1250000', '1250000'], ['R$ 4.300', '4300'], ['64,5', '64.5'], ['', ''],
  ['abc', null], ['-5', null], ['1,234', null], ['1.2.3', null],
])('the typed number %s is read as %s', (typed, value) => {
  expect(parseDecimal(typed)).toBe(value)
})

test('a stored amount fills the field and is read back the same', () => {
  expect(Number(parseDecimal(toInput('1250000.50')))).toBe(1250000.5)
  expect(parseDecimal(toInput('0.00'))).toBe('0')
})

function listingForm(changes: Record<string, string> = {}) {
  const form = new FormData()
  const values = {
    listing_type: 'rent', property_type: 'apartment', title: ' Apartamento claro ', description: 'Perto do metrô, com varanda.',
    price_brl: '4.300', condo_fee_brl: '', iptu_yearly_brl: '1.200,50', postal_code: '05435-000', street: 'Rua Harmonia',
    street_number: '512', complement: '', neighborhood: 'Vila Madalena', city: 'São Paulo', state: 'SP',
    bedrooms: '2', bathrooms: '', parking_spaces: '1', area_sqm: '70,5', original_listing_url: 'https://alfa.example/1',
    photos: 'https://fotos.example/1.jpg\n\nhttps://fotos.example/2.jpg', ...changes,
  }
  Object.entries(values).forEach(([name, value]) => form.set(name, value))
  return form
}

test('the listing form becomes the data the API expects', () => {
  const { payload, errors } = readListing(listingForm())
  expect(errors).toEqual({})
  expect(payload).toMatchObject({
    title: 'Apartamento claro', price_brl: '4300', condo_fee_brl: null, iptu_yearly_brl: '1200.50', complement: null,
    bedrooms: 2, bathrooms: 0, area_sqm: '70.5', image_url: 'https://fotos.example/1.jpg',
    image_urls: ['https://fotos.example/1.jpg', 'https://fotos.example/2.jpg'],
  })
})

test('the listing form points out each field to fix', () => {
  const { errors } = readListing(listingForm({
    title: 'Oi', price_brl: 'a combinar', postal_code: '123', original_listing_url: 'alfa', photos: 'https://ok.example/1.jpg\njavascript:alert(1)',
  }))
  expect(Object.keys(errors).sort()).toEqual(['original_listing_url', 'photos', 'postal_code', 'price_brl', 'title'])
  expect(errors.photos).toContain('javascript:alert(1)')
})

test('a tampered page address falls back to safe values', () => {
  const search = fromPageParams(new URLSearchParams('finalidade=x&tipo=constructor&quartos=99&pagina=-2'))
  expect(search).toEqual(emptySearch)
  expect(toApiParams(search).toString()).toBe('listing_type=sale&page=1')
})

test('a suggested place can be chosen with the keyboard', async () => {
  const places = [
    { city: 'São Paulo', state: 'SP', neighborhood: null, homes: 5 },
    { city: 'São Paulo', state: 'SP', neighborhood: 'São João', homes: 1 },
  ]
  vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify(places))))
  function Address() { const { pathname, search } = useLocation(); return <output>{pathname + search}</output> }
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter><SearchBar initial={emptySearch} /><Address /></MemoryRouter>
    </QueryClientProvider>,
  )
  const user = userEvent.setup()
  await user.type(screen.getByRole('combobox', { name: 'Onde' }), 'sao')
  await screen.findByRole('option', { name: /São João/ })
  await user.keyboard('{ArrowDown}{ArrowDown}{Enter}')
  expect(screen.getByRole<HTMLInputElement>('combobox', { name: 'Onde' }).value).toBe('São João, São Paulo')
  await user.click(screen.getByRole('button', { name: 'Buscar imóveis' }))
  const address = new URL(screen.getByRole('status').textContent!, 'http://x')
  expect(address.pathname).toBe('/buscar')
  expect(address.searchParams.get('bairro')).toBe('São João')
})

test('applying an amount keeps the keyboard in the field, and clearing filters empties it', async () => {
  function Page() {
    const [search, setSearch] = useState(emptySearch)
    return <Filters search={search} onChange={setSearch} />
  }
  render(<Page />)
  const field = within(screen.getByRole('group', { name: 'Preço (R$)' })).getByLabelText('Até') as HTMLInputElement
  await userEvent.type(field, '900000{Enter}')
  expect(field.isConnected).toBe(true)
  expect(document.activeElement).toBe(field)
  expect(field.value).toBe('900.000')
  await userEvent.clear(field)
  await userEvent.type(field, 'mil{Enter}')
  expect(screen.getByRole('alert').textContent).toContain('só números')
  await userEvent.clear(field)
  await userEvent.type(field, '800000{Tab}')
  expect(document.activeElement).not.toBe(field)
  await userEvent.click(screen.getByRole('button', { name: 'Limpar filtros' }))
  expect(field.value).toBe('')
})
