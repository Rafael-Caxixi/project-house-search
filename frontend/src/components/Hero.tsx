import { useEffect, useRef } from 'react'
import { emptySearch } from '../lib/searchParams'
import { SearchBar } from './SearchBar'

const picture = {
  src: '/img/inicio-1400.webp',
  srcSet: '/img/inicio-1400.webp 1400w, /img/inicio-2400.webp 2400w',
  sizes: 'max(100vw, 178svh)',
  alt: '',
}

/**
 * The same photo is drawn twice: whole behind the title, and again cut along the roof in
 * front of it. That is what lets the title rise from behind the house.
 */
export function Hero() {
  const stage = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const allowed = window.matchMedia('(hover: hover) and (prefers-reduced-motion: no-preference)')
    let frame = 0
    function follow(event: PointerEvent) {
      if (!allowed.matches || frame) return
      frame = requestAnimationFrame(() => {
        frame = 0
        stage.current?.style.setProperty('--lean', String(event.clientX / window.innerWidth - 0.5))
      })
    }
    window.addEventListener('pointermove', follow, { passive: true })
    return () => { window.removeEventListener('pointermove', follow); cancelAnimationFrame(frame) }
  }, [])

  return (
    <section className="hero">
      <div className="hero-stage" ref={stage}>
        <img className="hero-photo" {...picture} fetchPriority="high" />
        <h1>O mesmo imóvel,<br />todos os preços.</h1>
        <img className="hero-photo hero-house" {...picture} aria-hidden />
      </div>
      <div className="wrap hero-search"><SearchBar initial={emptySearch} /></div>
    </section>
  )
}
