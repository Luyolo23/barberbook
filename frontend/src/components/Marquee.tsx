const phrases = [
  'Precision fades',
  'Beard sculpting',
  'Hot towel finish',
  'Clean line-ups',
  'No double bookings',
  'Walk-ins welcome',
]

export function Marquee() {
  return (
    <div className="marquee" aria-hidden="true">
      <div className="marquee-track">
        {[...phrases, ...phrases].map((phrase, index) => (
          <span key={`${phrase}-${index}`} className="marquee-item">
            <span className="marquee-dot" />
            {phrase}
          </span>
        ))}
      </div>
    </div>
  )
}
