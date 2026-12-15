import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { GridSkeleton, HomeGrid, LoadError } from '../components/HomeGrid'
import { useFavorites } from '../hooks/account'
import { useTitle } from '../hooks/useTitle'
import { removeFavoriteEntry } from '../lib/api'

export function FavoritesPage() {
  useTitle('Favoritos | Morada')
  const queryClient = useQueryClient()
  const { list } = useFavorites()
  const remove = useMutation({
    mutationFn: removeFavoriteEntry,
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['favorites'] }),
  })
  const homes = list.data?.flatMap(entry => entry.home ?? []) ?? []
  const unavailable = list.data?.filter(entry => !entry.home) ?? []
  return (
    <div className="wrap page">
      <h1 className="page-title">Favoritos</h1>
      {list.isPending && <GridSkeleton />}
      {list.isError && <LoadError message={list.error.message} onRetry={() => void list.refetch()} />}
      {list.data?.length === 0 && (
        <div className="notice">
          <p>Você ainda não salvou nenhum imóvel. Toque no coração de um anúncio para guardá-lo aqui.</p>
          <Link className="button" to="/buscar">Buscar imóveis</Link>
        </div>
      )}
      {homes.length > 0 && <HomeGrid homes={homes} />}
      {unavailable.length > 0 && (
        <section className="unavailable" aria-labelledby="indisponiveis">
          <h2 id="indisponiveis">Indisponíveis</h2>
          <p className="muted">Estes imóveis saíram do ar depois que você os salvou.</p>
          {remove.isError && <p className="error" role="alert">{remove.error.message}</p>}
          <ul className="rows">
            {unavailable.map(entry => (
              <li key={entry.id}>
                <span>{entry.title}</span>
                <button type="button" className="button button-quiet" disabled={remove.isPending} aria-label={`Remover ${entry.title} dos favoritos`} onClick={() => remove.mutate(entry.id)}>Remover</button>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  )
}
