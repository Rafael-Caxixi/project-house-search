import { useEffect, useRef } from 'react'
import { useMutation } from '@tanstack/react-query'
import { ChevronDown, CircleUserRound } from 'lucide-react'
import { Link, Outlet, useLocation } from 'react-router-dom'
import { logout, type AuthUser } from '../lib/api'
import { useCurrentUser } from '../hooks/account'

function Brand() {
  return (
    <Link className="brand" to="/" aria-label="Morada, página inicial">
      <svg viewBox="0 0 26 18" width="28" height="20" aria-hidden><path d="M0 4h13l6-4h7v4h-4v14h-5V8H5v10H0z" fill="currentColor" /></svg>
      morada
    </Link>
  )
}

function AccountMenu({ user }: { user: AuthUser }) {
  const menu = useRef<HTMLDetailsElement>(null)
  const { pathname } = useLocation()
  const signOut = useMutation({
    mutationFn: logout,
    // A full load leaves nothing of the account in memory.
    onSuccess: () => window.location.assign('/'),
  })
  const close = () => menu.current?.removeAttribute('open')
  useEffect(close, [pathname])
  useEffect(() => {
    const outside = (event: PointerEvent) => { if (!menu.current?.contains(event.target as Node)) close() }
    document.addEventListener('pointerdown', outside)
    return () => document.removeEventListener('pointerdown', outside)
  }, [])
  return (
    <details
      className="menu" ref={menu}
      onKeyDown={event => { if (event.key === 'Escape') { close(); menu.current?.querySelector('summary')?.focus() } }}
    >
      <summary className="header-button"><CircleUserRound className="menu-icon" size={20} aria-hidden /><span className="sr-only">Conta de </span><span className="menu-name">{user.full_name.split(' ')[0]}</span><ChevronDown size={16} aria-hidden /></summary>
      <ul>
        <li><Link to="/favoritos">Favoritos</Link></li>
        {user.account_type === 'company' && <li><Link to="/painel">Meus anúncios</Link></li>}
        {user.is_admin && <li><Link to="/admin">Analisar anúncios</Link></li>}
        <li><button type="button" onClick={() => signOut.mutate()} disabled={signOut.isPending}>Sair</button></li>
        {signOut.isError && <li className="error" role="alert">{signOut.error.message}</li>}
      </ul>
    </details>
  )
}

function Header({ overlay }: { overlay: boolean }) {
  const location = useLocation()
  const { data: user } = useCurrentUser()
  const from = { from: location.pathname + location.search }
  return (
    <header className={overlay ? 'header header-overlay' : 'header'}>
      <div className="wrap">
        <Brand />
        <nav aria-label="Principal">
          <Link to="/buscar?finalidade=comprar">Comprar</Link>
          <Link to="/buscar?finalidade=alugar">Alugar</Link>
        </nav>
        {user ? (
          <div className="account"><AccountMenu user={user} /></div>
        ) : (
          <div className="account">
            <Link className="account-agency" to="/criar-conta?tipo=imobiliaria">Para imobiliárias</Link>
            <Link className="header-button" to="/entrar" state={from}>Entrar</Link>
          </div>
        )}
      </div>
    </header>
  )
}

export function Layout() {
  const { pathname } = useLocation()
  useEffect(() => { window.scrollTo(0, 0) }, [pathname])
  return (
    <>
      <a className="skip" href="#conteudo">Ir para o conteúdo</a>
      <Header overlay={pathname === '/'} />
      <main id="conteudo" tabIndex={-1}><Outlet /></main>
      <footer className="footer">
        <div className="wrap">
          <Brand />
          <p>O Morada reúne anúncios de imobiliárias. A negociação é feita direto com cada uma.</p>
        </div>
      </footer>
    </>
  )
}
