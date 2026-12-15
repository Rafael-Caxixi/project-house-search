import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useLocation, useNavigate } from 'react-router-dom'
import { addFavorite, getCurrentUser, getFavorites, removeFavorite, type AuthUser } from '../lib/api'

export const useCurrentUser = () => useQuery({
  queryKey: ['me'], queryFn: getCurrentUser, retry: false, staleTime: 60_000,
  // Finding an expired session in the background would close a form being filled in.
  refetchOnWindowFocus: false, refetchOnReconnect: false,
})

/** Where each kind of account starts after signing in. */
export const homeFor = (user: AuthUser) => (user.is_admin ? '/admin' : user.account_type === 'company' ? '/painel' : '/')

type AnyOffer = { id: string; home_key: string }

/** Saved homes of the signed-in person. Visitors are taken to sign in and brought back. */
export function useFavorites() {
  const navigate = useNavigate()
  const location = useLocation()
  const queryClient = useQueryClient()
  const { data: user } = useCurrentUser()
  const list = useQuery({ queryKey: ['favorites', user?.id], queryFn: getFavorites, enabled: Boolean(user) })
  const isSaved = (home: AnyOffer) => Boolean(list.data?.some(entry => entry.home?.home_key === home.home_key))
  const change = useMutation({
    mutationFn: (home: AnyOffer) => (isSaved(home) ? removeFavorite(home.id) : addFavorite(home.id)),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['favorites'] }),
  })
  return {
    list,
    isSaved,
    error: change.error?.message,
    toggle: (home: AnyOffer) => {
      if (user) change.mutate(home)
      else navigate('/entrar', { state: { from: location.pathname + location.search } })
    },
  }
}
