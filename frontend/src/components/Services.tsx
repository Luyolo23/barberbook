import type { Service } from '../types'
import { formatMoney } from '../lib/date'
import { AlertCircle, ArrowRight, Clock, Scissors } from './Icons'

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
        <div className="section-heading">
          <h2>Our services</h2>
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
            services.map((service) => (
              <article className="service-card" key={service.id}>
                <div className="service-top">
                  <span className="service-icon">
                    <Scissors />
                  </span>
                </div>
                <h3>{service.name}</h3>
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
