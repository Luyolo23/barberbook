import { Clock, MapPin, Scissors } from './Icons'

export function Footer() {
  return (
    <footer className="site-footer">
      <div className="container footer-grid">
        <div className="footer-brand">
          <a className="brand brand-light" href="#top">
            <span className="brand-mark">
              <Scissors />
            </span>
            <span className="brand-name">BarberBook</span>
          </a>
          <p>Book your next cut in seconds.</p>
        </div>

        <div className="footer-col">
          <h3>Find us</h3>
          <p>
            <MapPin />
            Johannesburg, Gauteng
          </p>
          <p>
            <Clock />
            Mon–Sat · 08:00–17:00
          </p>
        </div>

        <div className="footer-col">
          <h3>Quick links</h3>
          <a href="#book">Book an appointment</a>
          <a href="#services">View services</a>
          <a href="#manage">Manage a booking</a>
        </div>
      </div>

      <div className="container footer-bottom">
        <p>© {new Date().getFullYear()} BarberBook</p>
      </div>
    </footer>
  )
}
