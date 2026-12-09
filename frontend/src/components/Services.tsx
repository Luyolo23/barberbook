import type { Service } from '../types'
import { formatMoney } from '../lib/date'
import { AlertCircle, ArrowRight, Clock, Scissors } from './Icons'

const descriptions: Record<string, string> = {
  Haircut: 'A clean, tailored cut finished with a sharp line-up.',
  'Haircut + Beard': 'The full reset — precision cut and beard sculpt.',
  'Beard Trim': 'Shape, trim and detail for a sharper jawline.',
  'Haircut + Wash': 'Cut, wash and finish for the full fresh-up.',
}

interface ServicesProps {
  services: Service[]
  loading: boolean
  error: string | null
  onBook: (serviceId: number) => void
}

export function Services({ services, loading, error, onBook }: ServicesProps) {
  return (
    <section className="section services-section" id="services">
      <div className="container">
        <div className="section-heading split-heading">
          <div>
            <p className="eyebrow">
              <span className="eyebrow-dot" />
              The menu
            </p>
            <h2>
              Good hair.
              <br />
              No guesswork.
            </h2>
          </div>
          <p className="section-note">
            Every service is timed to the minute, so the chair is ready when you are. Pick a
            service below and we will jump you straight into booking.
          </p>
        </div>

        {error && (
          <div className="alert alert-error" role="alert">
            <AlertCircle />
            <span>{error}</span>
          </div>
        )}

        <div className="services-grid">
          {loading &&
            Array.from({ length: 4 }, (_, index) => (
              <div className="service-card service-skeleton" key={index}>
                <span className="skeleton-line skeleton-short" />
                <span className="skeleton-line skeleton-title" />
                <span className="skeleton-line" />
                <span className="skeleton-line skeleton-medium" />
              </div>
            ))}

          {!loading &&
            services.map((service, index) => (
              <article
                className={`service-card ${index === 1 ? 'service-card-featured' : ''}`}
                key={service.id}
              >
                <div className="service-top">
                  <span className="service-index">{String(index + 1).padStart(2, '0')}</span>
                  <span className="service-icon">
                    <Scissors />
                  </span>
                </div>
                {index === 1 && <span className="service-tag">Most booked</span>}
                <h3>{service.name}</h3>
                <p>{descriptions[service.name] ?? 'A sharp, considered finish by our barbers.'}</p>
                <div className="service-meta">
                  <span>
                    <Clock />
                    {service.duration_minutes} min
                  </span>
                  <strong>{formatMoney(service.price)}</strong>
                </div>
                <button type="button" className="service-book" onClick={() => onBook(service.id)}>
                  Book this
                  <ArrowRight />
                </button>
              </article>
            ))}
        </div>
      </div>
    </section>
  )
}
