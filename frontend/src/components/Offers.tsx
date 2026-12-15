import { ArrowUpRight } from 'lucide-react'
import { visitUrl, type HomeDetail } from '../lib/api'
import { formatMoney, formatPrice } from '../lib/format'

const fee = (value: string | null) => (value === null ? 'não informado' : formatMoney(value))

/** Every agency advertising this home, cheapest first (the API already sorts them). */
export function Offers({ home }: { home: HomeDetail }) {
  const lowest = Number(home.offers[0]?.price_brl)
  const compared = home.offers.length > 1 && home.offers.some(offer => Number(offer.price_brl) > lowest)
  return (
    <ul className="offers">
      {home.offers.map(offer => {
        const best = compared && Number(offer.price_brl) === lowest
        const agency = offer.company_name ?? 'Imobiliária não informada'
        return (
          <li key={offer.id}>
            <div className="offer-agency">
              <strong>{agency}</strong>
              <span className="muted">Condomínio {fee(offer.condo_fee_brl)} · IPTU anual {fee(offer.iptu_yearly_brl)}</span>
            </div>
            <div className="offer-price">
              <strong className={best ? 'best' : undefined}>{formatPrice(offer.price_brl, home.listing_type)}</strong>
              {best && <span className="best">Menor preço</span>}
              {compared && !best && <span className="muted">{formatMoney(Number(offer.price_brl) - lowest)} a mais</span>}
            </div>
            <a className={best || !compared ? 'button' : 'button button-quiet'} href={visitUrl(offer.id)} target="_blank" rel="noopener nofollow" aria-label={`Ver na imobiliária ${agency} (abre em nova aba)`}>
              Ver na imobiliária <ArrowUpRight size={16} aria-hidden />
            </a>
          </li>
        )
      })}
    </ul>
  )
}
