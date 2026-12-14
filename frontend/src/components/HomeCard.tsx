import { Heart } from 'lucide-react'
import { Link } from 'react-router-dom'
import type { HomeSummary } from '../lib/api'
import { formatAddress, formatFeatures, formatMoney, formatPrice, plural } from '../lib/format'
import { Photo } from './Photo'

type Props = { home: HomeSummary; saved: boolean; onToggleSaved: (home: HomeSummary) => void }

export function HomeCard({ home, saved, onToggleSaved }: Props) {
  const compared = home.company_count > 1
  const difference = Number(home.max_price_brl) - Number(home.min_price_brl)
  return (
    <article className="card">
      <Photo src={home.image_url} alt="" className="card-photo" />
      <button
        type="button" className="save" aria-pressed={saved}
        aria-label={saved ? `Remover ${home.title} dos favoritos` : `Salvar ${home.title}`}
        onClick={() => onToggleSaved(home)}
      >
        <Heart size={18} fill={saved ? 'currentColor' : 'none'} aria-hidden />
      </button>
      <div className="card-body">
        <p className="card-price">
          {compared && <span>A partir de</span>}
          <strong className={compared ? 'best' : undefined}>{formatPrice(home.min_price_brl, home.listing_type)}</strong>
        </p>
        <h3><Link to={`/imovel/${home.id}`}>{home.title}</Link></h3>
        <p className="muted">{formatAddress({ ...home, postal_code: null })}</p>
        <p className="features">{formatFeatures(home).join(' · ')}</p>
        <div className="card-foot">
          <p>
            {compared ? plural(home.company_count, 'imobiliária anuncia', 'imobiliárias anunciam') : home.company_name ?? 'Imobiliária não informada'}
            {compared && difference > 0 && <span className="muted">Diferença de {formatMoney(difference)}</span>}
          </p>
          <span className="card-action" aria-hidden>{compared ? 'Comparar ofertas' : 'Ver imóvel'}</span>
        </div>
      </div>
    </article>
  )
}
