import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Heart } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { LoadError } from '../components/HomeGrid'
import { Offers } from '../components/Offers'
import { Photo } from '../components/Photo'
import { useFavorites } from '../hooks/account'
import { useTitle } from '../hooks/useTitle'
import { ApiError, getHome } from '../lib/api'
import { formatAddress, formatFeatures, PROPERTY_TYPES } from '../lib/format'

export function PropertyPage() {
  const { id = '' } = useParams()
  const favorites = useFavorites()
  const [openGallery, setOpenGallery] = useState<string | null>(null)
  const home = useQuery({
    queryKey: ['home', id],
    queryFn: () => getHome(id),
    retry: (count, error) => !(error instanceof ApiError && error.status < 500 && error.status > 0) && count < 2,
  })
  useTitle(home.data ? `${home.data.title} | Morada` : 'Imóvel | Morada')

  if (home.isPending) return <div className="wrap page" role="status" aria-label="Carregando imóvel"><div className="photo gallery-skeleton" /></div>
  if (home.isError) {
    const gone = home.error instanceof ApiError && [404, 422].includes(home.error.status)
    return (
      <div className="wrap page">
        {gone ? (
          <div className="notice">
            <h1>Este imóvel saiu do ar</h1>
            <p>Ele pode ter sido vendido, alugado ou retirado pela imobiliária.</p>
            <Link className="button" to="/buscar">Buscar outros imóveis</Link>
          </div>
        ) : <LoadError message={home.error.message} onRetry={() => void home.refetch()} />}
      </div>
    )
  }

  const { data } = home
  const photos = data.image_urls.length > 0 ? data.image_urls : [data.image_url]
  const allPhotos = openGallery === id
  const saved = favorites.isSaved(data)
  const several = data.offers.length > 1
  return (
    <div className="wrap page">
      <div className={allPhotos ? 'gallery gallery-all' : 'gallery'} data-count={Math.min(photos.length, 3)}>
        {photos.map((url, index) => <Photo key={index} src={url} alt={`Foto ${index + 1} de ${data.title}`} />)}
      </div>
      <div className="property-actions">
        {photos.length > 3 && (
          <button type="button" className="button button-quiet" aria-expanded={allPhotos} onClick={() => setOpenGallery(allPhotos ? null : id)}>
            {allPhotos ? 'Mostrar menos fotos' : `Ver as ${photos.length} fotos`}
          </button>
        )}
        <button type="button" className="button button-quiet" aria-pressed={saved} onClick={() => favorites.toggle(data)}>
          <Heart size={17} fill={saved ? 'currentColor' : 'none'} aria-hidden /> {saved ? 'Salvo nos favoritos' : 'Salvar imóvel'}
        </button>
        {favorites.error && <p className="error" role="alert">{favorites.error}</p>}
      </div>
      <div className="property">
        <div className="property-head">
          <p className="muted">{PROPERTY_TYPES[data.property_type]} {data.listing_type === 'rent' ? 'para alugar' : 'à venda'}</p>
          <h1>{data.title}</h1>
          <p>{formatAddress(data)}</p>
          <p className="features">{formatFeatures(data).join(' · ')}</p>
        </div>
        <section aria-labelledby="ofertas">
          <h2 id="ofertas">{several ? `${data.offers.length} ofertas para este imóvel` : 'Quem anuncia'}</h2>
          <Offers home={data} />
        </section>
        <section aria-labelledby="sobre">
          <h2 id="sobre">Sobre o imóvel</h2>
          <p className="description">{data.description}</p>
        </section>
      </div>
    </div>
  )
}
