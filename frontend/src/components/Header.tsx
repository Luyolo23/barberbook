import { useState } from 'react'
import { Close, Menu, Scissors } from './Icons'

const links = [
  { href: '#book', label: 'Book' },
  { href: '#services', label: 'Services' },
  { href: '#manage', label: 'Manage booking' },
]

export function Header() {
  const [open, setOpen] = useState(false)

  return (
    <header className="site-header">
      <div className="container header-inner">
        <a className="brand" href="#top" onClick={() => setOpen(false)}>
          <span className="brand-mark">
            <Scissors />
          </span>
          <span className="brand-name">BarberBook</span>
        </a>

        <nav id="site-nav" className={`site-nav ${open ? 'is-open' : ''}`} aria-label="Main navigation">
          {links.map((link) => (
            <a key={link.href} href={link.href} onClick={() => setOpen(false)}>
              {link.label}
            </a>
          ))}
          <a className="btn btn-primary btn-small nav-cta" href="#book" onClick={() => setOpen(false)}>
            Book now
          </a>
        </nav>

        <button
          type="button"
          className="menu-toggle"
          aria-expanded={open}
          aria-controls="site-nav"
          aria-label={open ? 'Close menu' : 'Open menu'}
          onClick={() => setOpen((value) => !value)}
        >
          {open ? <Close /> : <Menu />}
        </button>
      </div>
    </header>
  )
}
