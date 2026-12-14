import type { HomeSummary } from '../lib/api'
import { useFavorites } from '../hooks/account'
import { HomeCard } from './HomeCard'

export function HomeGrid({ homes, rows = false }: { homes: HomeSummary[]; rows?: boolean }) {
  const favorites = useFavorites()
  return (
    <>
      {favorites.error && <p className="notice" role="alert">{favorites.error}</p>}
      <div className={rows ? 'grid grid-rows' : 'grid'}>
        {homes.map(home => <HomeCard key={home.id} home={home} saved={favorites.isSaved(home)} onToggleSaved={favorites.toggle} />)}
      </div>
    </>
  )
}

export function GridSkeleton() {
  return (
    <div className="grid" role="status" aria-label="Carregando imóveis">
      {[0, 1, 2].map(item => <div key={item} className="card card-skeleton"><div className="photo card-photo" /><div className="card-body"><i /><i /><i /></div></div>)}
    </div>
  )
}

export function LoadError({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="notice" role="alert">
      <p>{message}</p>
      <button type="button" className="button button-quiet" onClick={onRetry}>Tentar de novo</button>
    </div>
  )
}
