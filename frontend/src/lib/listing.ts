import type { ListingPayload, ListingType, ModerationStatus, PropertyType } from './api'
import { parseDecimal } from './format'

export const STATES = [
  'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA', 'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN',
  'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO',
]
export const STATUS_LABELS: Record<ModerationStatus, string> = {
  pending: 'Em análise', approved: 'Publicado', rejected: 'Recusado',
}
export const MAX_PHOTOS = 10

const isWebAddress = (value: string) => {
  try { return value.length <= 2048 && ['http:', 'https:'].includes(new URL(value).protocol) } catch { return false }
}

/** Reads the listing form. Each key in `errors` is the name of a field to fix. */
export function readListing(form: FormData): { payload: ListingPayload; errors: Record<string, string> } {
  const errors: Record<string, string> = {}
  const text = (name: string) => String(form.get(name) ?? '').trim()

  function required(name: string, min: number, message: string) {
    const value = text(name)
    if (value.length < min) errors[name] = message
    return value
  }
  function amount(name: string, message: string) {
    const value = parseDecimal(text(name))
    if (value === null) errors[name] = message
    return value || null
  }
  function count(name: string) {
    const value = Number(text(name) || 0)
    if (!Number.isInteger(value) || value < 0 || value > 50) errors[name] = 'Use um número de 0 a 50.'
    return value
  }

  const photos = text('photos').split('\n').map(line => line.trim()).filter(Boolean)
  const badPhoto = photos.find(line => !isWebAddress(line))
  if (badPhoto) errors.photos = `Este link não abre uma página da internet: ${badPhoto.slice(0, 80)}`
  else if (photos.length > MAX_PHOTOS) errors.photos = `Use no máximo ${MAX_PHOTOS} fotos. Há ${photos.length} links.`

  const price = amount('price_brl', 'Escreva o preço só com números, como 450.000.')
  if (!errors.price_brl && !(Number(price) > 0)) errors.price_brl = 'Informe o preço do imóvel.'
  const area = amount('area_sqm', 'Escreva a área só com números, como 64,5.')
  if (area !== null && Number(area) === 0) errors.area_sqm = 'A área precisa ser maior que zero.'
  if (!/^\d{5}-?\d{3}$/.test(text('postal_code'))) errors.postal_code = 'O CEP tem 8 números, como 05422-001.'
  if (!isWebAddress(text('original_listing_url'))) errors.original_listing_url = 'Cole o endereço completo, começando com https://.'

  return {
    errors,
    payload: {
      listing_type: text('listing_type') as ListingType,
      property_type: text('property_type') as PropertyType,
      title: required('title', 5, 'Escreva um título com pelo menos 5 letras.'),
      description: required('description', 20, 'Descreva o imóvel com pelo menos 20 letras.'),
      price_brl: price ?? '',
      condo_fee_brl: amount('condo_fee_brl', 'Escreva o condomínio só com números, como 850.'),
      iptu_yearly_brl: amount('iptu_yearly_brl', 'Escreva o IPTU só com números, como 2.100.'),
      postal_code: text('postal_code'),
      street: required('street', 2, 'Informe a rua.'),
      street_number: required('street_number', 1, 'Informe o número.'),
      complement: text('complement') || null,
      neighborhood: required('neighborhood', 2, 'Informe o bairro.'),
      city: required('city', 2, 'Informe a cidade.'),
      state: required('state', 2, 'Escolha o estado.'),
      bedrooms: count('bedrooms'), bathrooms: count('bathrooms'), parking_spaces: count('parking_spaces'),
      area_sqm: area,
      original_listing_url: text('original_listing_url'),
      image_url: photos[0] ?? null,
      image_urls: photos,
    },
  }
}
