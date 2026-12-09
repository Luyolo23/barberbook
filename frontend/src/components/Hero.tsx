import { ArrowRight, Calendar, Check, Clock, Scissors, Sparkle } from './Icons'

interface HeroProps {
  serviceCount: number
}

export function Hero({ serviceCount }: HeroProps) {
  return (
    <section className="hero" id="top">
      <div className="container hero-grid">
        <div className="hero-copy">
          <p className="eyebrow">
            <span className="eyebrow-dot" />
            Johannesburg · Mon–Sat
          </p>
          <h1>
            Sharp cuts.
            <br />
            <span className="hero-accent">Zero</span> double bookings.
          </h1>
          <p className="hero-lede">
            Skip the back-and-forth WhatsApps. Choose your cut, pick a chair, and lock in a
            time that is yours — automatically checked against every other booking.
          </p>
          <div className="hero-actions">
            <a className="btn btn-primary" href="#book">
              Book an appointment
              <ArrowRight />
            </a>
            <a className="btn btn-ghost" href="#services">
              Explore services
            </a>
          </div>
          <dl className="hero-stats">
            <div>
              <dt>Open hours</dt>
              <dd>08:00–17:00</dd>
            </div>
            <div>
              <dt>Services</dt>
              <dd>{serviceCount > 0 ? serviceCount : 4} on the menu</dd>
            </div>
            <div>
              <dt>Walk-ins</dt>
              <dd>Always welcome</dd>
            </div>
          </dl>
        </div>

        <div className="hero-visual">
          <div className="hero-glow" />
          <div className="hero-ring" />

          <article className="ticket">
            <div className="ticket-top">
              <span className="ticket-brand">
                <Scissors />
                BarberBook
              </span>
              <span className="status-chip">
                <Check />
                Confirmed
              </span>
            </div>

            <p className="ticket-kicker">Your next appointment</p>
            <h2 className="ticket-service">Haircut + Beard</h2>

            <div className="ticket-meta">
              <span>
                <Calendar />
                Thu, 10 Dec
              </span>
              <span>
                <Clock />
                10:00 — 10:45
              </span>
            </div>

            <div className="ticket-dashed" />

            <div className="ticket-footer">
              <div>
                <span className="ticket-label">Barber</span>
                <strong>Thabo Mokoena</strong>
              </div>
              <div>
                <span className="ticket-label">Total</span>
                <strong className="ticket-price">R180</strong>
              </div>
            </div>
          </article>

          <div className="float-card float-card-one">
            <span className="float-icon">
              <Check />
            </span>
            <span>
              <strong>Double-booking blocked</strong>
              <small>Every slot checked live</small>
            </span>
          </div>

          <div className="float-card float-card-two">
            <Sparkle />
            <span>Fresh fade ready</span>
          </div>
        </div>
      </div>
    </section>
  )
}
