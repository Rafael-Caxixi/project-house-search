import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Hero } from '../components/Hero'
import { GridSkeleton, HomeGrid, LoadError } from '../components/HomeGrid'
import { Offers } from '../components/Offers'
import { Photo } from '../components/Photo'
import { useTitle } from '../hooks/useTitle'
import { getHome, searchHomes } from '../lib/api'
import { formatAddress, formatFeatures, plural } from '../lib/format'

const list = (params: Record<string, string>) => searchHomes(new URLSearchParams(params))

export function HomePage() {
  useTitle('Morada: compare preços de imóveis')
  const compared = useQuery({ queryKey: ['homes', 'compared'], queryFn: () => list({ min_companies: '2', page_size: '4' }) })
  const recent = useQuery({ queryKey: ['homes', 'recent'], queryFn: () => list({ page_size: '10' }) })
  const [first, ...others] = compared.data?.items ?? []
  const example = useQuery({ queryKey: ['home', first?.id], queryFn: () => getHome(first!.id), enabled: Boolean(first) })
  // Homes already shown above are not repeated below.
  const shown = new Set(compared.data?.items.map(home => home.id))
  const recentHomes = recent.data?.items.filter(home => !shown.has(home.id)).slice(0, 6) ?? []

  return (
    <>
      <Hero />

      {example.data && (
        <section className="wrap section example" aria-labelledby="comparar">
          <div className="section-title">
            <h2 id="comparar">Um imóvel, {plural(example.data.offers.length, 'oferta', 'ofertas')}</h2>
            <p>O endereço é o mesmo. O valor pedido, nem sempre.</p>
          </div>
          <div className="example-body">
            <Photo src={example.data.image_url} alt={`Foto de ${example.data.title}`} />
            <div>
              <h3><Link to={`/imovel/${example.data.id}`}>{example.data.title}</Link></h3>
              <p className="muted">{formatAddress({ ...example.data, postal_code: null })}</p>
              <p className="features">{formatFeatures(example.data).join(' · ')}</p>
              <Offers home={example.data} />
            </div>
          </div>
        </section>
      )}

      {others.length > 0 && (
        <section className="wrap section" aria-labelledby="mais-ofertas">
          <div className="section-title"><h2 id="mais-ofertas">Anunciados por mais de uma imobiliária</h2></div>
          <HomeGrid homes={others} />
        </section>
      )}

      {(recent.isPending || recent.isError || recentHomes.length > 0 || recent.data?.total === 0) && (
        <section className="wrap section" aria-labelledby="recentes">
          <div className="section-title">
            <h2 id="recentes">Publicados recentemente</h2>
            <Link to="/buscar">Ver todos os imóveis</Link>
          </div>
          {recent.isPending && <GridSkeleton />}
          {recent.isError && <LoadError message={recent.error.message} onRetry={() => void recent.refetch()} />}
          {recentHomes.length > 0 && <HomeGrid homes={recentHomes} />}
          {recent.data?.total === 0 && <p className="notice">Os primeiros imóveis ainda estão em análise. Volte em breve.</p>}
        </section>
      )}

      <section className="wrap section" aria-labelledby="como-funciona">
        <div className="section-title"><h2 id="como-funciona">Como funciona</h2></div>
        <ol className="steps">
          <li><h3>Busque pelo lugar</h3><p>Escolha a cidade ou o bairro. Cada imóvel aparece uma vez, mesmo com vários anúncios.</p></li>
          <li><h3>Compare as ofertas</h3><p>Veja preço, condomínio e IPTU de cada imobiliária, da mais barata para a mais cara.</p></li>
          <li><h3>Fale com a imobiliária</h3><p>O botão leva ao anúncio original. A negociação é direta, sem passar pelo Morada.</p></li>
        </ol>
      </section>

      <section className="agencies">
        <div className="wrap">
          <div>
            <h2>Sua imobiliária também pode estar aqui</h2>
            <p>Crie a conta, cadastre os imóveis e receba visitas direto no seu site. Cada anúncio passa por análise antes de aparecer.</p>
          </div>
          <Link className="button button-large button-light" to="/criar-conta?tipo=imobiliaria">Cadastrar imobiliária</Link>
        </div>
      </section>
    </>
  )
}
