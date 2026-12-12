export default function HawaMahalIcon({ className = 'w-4 h-4' }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.4"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-label="Hawa Mahal Jaipur"
    >
      {/* Top finial and crown dome */}
      <path d="M12 2.5v1.5" />
      <path d="M9.5 6.5c0-1.5 1.1-2.5 2.5-2.5s2.5 1 2.5 2.5" />
      {/* Upper tier */}
      <path d="M8.5 10V7.5c0-.6.5-1 1-1h5c.5 0 1 .4 1 1V10" />
      <path d="M11 10V8.2a1 1 0 0 1 2 0V10" />
      {/* Middle honeycomb jharokha tier */}
      <path d="M5.5 15v-4c0-.6.4-1 1-1h11c.6 0 1 .4 1 1v4" />
      <path d="M8 15v-2.5a1 1 0 0 1 2 0V15" />
      <path d="M11 15v-2.5a1 1 0 0 1 2 0V15" />
      <path d="M14 15v-2.5a1 1 0 0 1 2 0V15" />
      {/* Lower facade */}
      <path d="M4 20.5V16c0-.5.4-1 1-1h14c.6 0 1 .5 1 1v4.5" />
      <path d="M7.5 20.5v-2.8a1.2 1.2 0 0 1 2.4 0v2.8" />
      <path d="M14.1 20.5v-2.8a1.2 1.2 0 0 1 2.4 0v2.8" />
      {/* Base */}
      <path d="M2.5 20.5h19" />
    </svg>
  )
}
