import { useState } from 'react'
import { ImageOff } from 'lucide-react'

type Props = { src: string | null | undefined; alt: string; className?: string }

/** A listing photo, or a neutral space when it is missing or fails to load. */
export function Photo({ src, alt, className = '' }: Props) {
  const [failed, setFailed] = useState<string | null>(null)
  if (!src || failed === src) {
    return <div className={`photo photo-empty ${className}`}><ImageOff size={22} aria-hidden /><span>Sem foto</span></div>
  }
  return <img className={`photo ${className}`} src={src} alt={alt} loading="lazy" referrerPolicy="no-referrer" onError={() => setFailed(src)} />
}
