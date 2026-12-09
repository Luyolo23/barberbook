import { useEffect, useState } from 'react'
import { BookingWizard } from './components/BookingWizard'
import { Footer } from './components/Footer'
import { Header } from './components/Header'
import { Hero } from './components/Hero'
import { ManageBooking } from './components/ManageBooking'
import { Marquee } from './components/Marquee'
import { Services } from './components/Services'
import { describeError, getServices } from './lib/api'
import type { Service } from './types'

function scrollToSection(id: string) {
  document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

export default function App() {
  const [services, setServices] = useState<Service[]>([])
  const [servicesLoading, setServicesLoading] = useState(true)
  const [servicesError, setServicesError] = useState<string | null>(null)
  const [selectedServiceId, setSelectedServiceId] = useState<number | null>(null)
  const [manageId, setManageId] = useState<number | null>(null)

  useEffect(() => {
    let active = true

    getServices()
      .then((result) => {
        if (active) setServices(result)
      })
      .catch((error) => {
        if (active) setServicesError(describeError(error))
      })
      .finally(() => {
        if (active) setServicesLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  function chooseService(serviceId: number) {
    setSelectedServiceId(serviceId)
    scrollToSection('book')
  }

  function manageBooking(bookingId: number) {
    setManageId(bookingId)
    window.setTimeout(() => scrollToSection('manage'), 50)
  }

  return (
    <>
      <Header />
      <main>
        <Hero serviceCount={services.length} />
        <Marquee />
        <BookingWizard
          services={services}
          servicesLoading={servicesLoading}
          servicesError={servicesError}
          selectedServiceId={selectedServiceId}
          onSelectService={setSelectedServiceId}
          onManage={manageBooking}
        />
        <Services
          services={services}
          loading={servicesLoading}
          error={servicesError}
          onBook={chooseService}
        />
        <ManageBooking requestedId={manageId} />
      </main>
      <Footer />
    </>
  )
}
