import { ArrowRight, ShieldCheck, Sparkles, CheckCircle2, Layers } from 'lucide-react'
import HawaMahalIcon from '../components/HawaMahalIcon'

const ARTISAN_CARDS = [
  { group: 'Blue Pottery', metric: 'Glaze & Fragility', tag: 'Jaipur Craft I' },
  { group: 'Block Print Textiles', metric: 'Dye & Weave QA', tag: 'Sanganer & Bagru' },
  { group: 'Zari Embroidery', metric: 'Thread & Finishing', tag: 'Gota Patti' },
]

export default function LandingPage({ onOpenLogin, onQuickDemo }) {
  return (
    <div className="min-h-screen bg-[#2C0B07] p-3 sm:p-6 md:p-8 flex flex-col items-center">
      <div className="w-full max-w-[1340px] bg-[#F7F2EA] text-[#1F1410] shadow-2xl border border-[#4D1912] flex flex-col">
        {/* Top Minimal Editorial Bar (Image 1 Layout) */}
        <header className="border-b border-[#1F1410]/15 px-6 sm:px-10 py-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span
              className="w-7 h-7 border border-[#1F1410]/30 flex items-center justify-center text-[#D94114]"
              title="Hawa Mahal • Jaipur"
            >
              <HawaMahalIcon className="w-4 h-4" />
            </span>
            <span className="hidden sm:inline text-[10px] uppercase tracking-[0.22em] text-[#6B4F43]">
              Jaipur • Craft Intelligence
            </span>
          </div>

          <span className="font-editorial italic text-2xl sm:text-3xl tracking-tight text-[#1F1410]">
            ZariBazaar
          </span>

          <button
            onClick={onOpenLogin}
            className="text-[11px] uppercase tracking-[0.18em] font-semibold px-4 py-2 border border-[#1F1410]/35 hover:bg-[#D94114] hover:text-[#F7F2EA] hover:border-[#D94114] transition-colors cursor-pointer"
          >
            Sign In
          </button>
        </header>

        {/* Museum Poster Hero Section (Image 1 Inspiration) */}
        <section className="px-6 sm:px-12 pt-12 pb-10 relative border-b border-[#1F1410]/15">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
            <div className="lg:col-span-2 hidden lg:block text-[10px] uppercase tracking-[0.22em] text-[#6B4F43] leading-relaxed">
              HERITAGE CRAFT
              <br />
              INTELLIGENCE
            </div>

            <div className="lg:col-span-8 text-center relative py-4">
              <h1 className="font-editorial text-5xl sm:text-7xl md:text-8xl leading-[0.9] tracking-tight text-[#D94114] uppercase">
                The Craft
                <br />
                That Keeps
                <br />
                Speaking
              </h1>
              <p className="mt-6 text-sm sm:text-base text-[#5E473E] max-w-xl mx-auto leading-relaxed">
                AI-powered Hindi + English customer review triage for Jaipur&apos;s artisan collectives—anonymising
                PII, scoring confidence, verifying counts with Excel formulas, and drafting consistent replies.
              </p>
            </div>

            <div className="lg:col-span-2 hidden lg:block text-right text-[10px] uppercase tracking-[0.22em] text-[#6B4F43] leading-relaxed">
              JAIPUR
              <br />
              1,200 / MO
            </div>
          </div>

          {/* Framed Heritage Cards + Vermilion Exhibition CTA Strip */}
          <div className="mt-10 grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
            <div className="lg:col-span-6 bg-[#D94114] text-[#F7F2EA] p-6 sm:p-8 flex flex-col justify-between">
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <h2 className="font-editorial text-3xl leading-none">
                  Active <span className="italic font-normal">Assistant</span>
                </h2>
                <span className="text-[10px] uppercase tracking-[0.2em] text-[#F7F2EA]/80">4-Stage Prompt Chain</span>
              </div>
              <p className="text-xs sm:text-sm text-[#F7F2EA]/90 mt-4 leading-relaxed uppercase tracking-[0.06em]">
                Upload synthetic reviews, strip customer identifiers, route low-confidence items (&lt;70%) to human
                review, and surface top complaints per artisan group.
              </p>
              <div className="mt-6 flex flex-wrap gap-3">
                <button
                  onClick={onOpenLogin}
                  className="inline-flex items-center gap-2 px-5 py-3 bg-[#F7F2EA] text-[#1F1410] text-xs font-bold uppercase tracking-[0.16em] hover:bg-[#1F1410] hover:text-[#F7F2EA] transition-colors cursor-pointer"
                >
                  Staff Sign In <ArrowRight className="w-4 h-4" />
                </button>
                <button
                  onClick={onQuickDemo}
                  className="inline-flex items-center gap-2 px-5 py-3 border border-[#F7F2EA]/60 text-[#F7F2EA] text-xs font-semibold uppercase tracking-[0.16em] hover:bg-[#F7F2EA]/10 transition-colors cursor-pointer"
                >
                  Enter Demo Workspace
                </button>
              </div>
            </div>

            <div className="lg:col-span-6 grid grid-cols-1 sm:grid-cols-3 gap-4">
              {ARTISAN_CARDS.map((card) => (
                <div
                  key={card.group}
                  className="border-4 border-[#5C3A21] bg-[#2C0B07] text-[#F7F2EA] p-4 flex flex-col justify-between shadow-md"
                >
                  <span className="text-[9px] uppercase tracking-[0.2em] text-[#F3D5B5]/70">{card.tag}</span>
                  <div className="my-5">
                    <h3 className="font-editorial text-xl text-[#F7F2EA] leading-snug">{card.group}</h3>
                    <p className="text-[11px] text-[#F3D5B5]/80 mt-1">{card.metric}</p>
                  </div>
                  <span className="text-[10px] uppercase tracking-[0.16em] text-[#D94114] font-semibold">
                    Tracked in Pipeline
                  </span>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Burnt Terracotta Architectural Showcase (Image 2 Inspiration) */}
        <section
          className="text-[#F7F2EA] px-6 sm:px-12 py-12"
          style={{
            background: 'radial-gradient(circle at 52% 35%, #C94D18 0%, #9E3407 45%, #4A1405 100%)',
          }}
        >
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            <div className="lg:col-span-5 space-y-4">
              <p className="text-[10px] uppercase tracking-[0.22em] text-[#F7F2EA]/75">
                Responsible AI &amp; Human-in-the-Loop
              </p>
              <h2 className="font-editorial text-4xl sm:text-5xl leading-[1.05]">
                Modern Care for <span className="italic font-normal">Jaipur Artisans</span>
              </h2>
              <p className="text-xs sm:text-sm text-[#F7F2EA]/85 leading-relaxed max-w-md">
                Every classification carries a confidence rating and verbatim Hinglish quote. Nothing ships without
                PII stripping and Excel COUNTIF verification.
              </p>
            </div>

            <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 border-t border-l border-[#F7F2EA]/20">
              <FeatureTile
                icon={ShieldCheck}
                title="01. Clean & Anonymise"
                desc="Deterministic Gate 1 masks names, phones, emails, and order IDs before LLM calls."
              />
              <FeatureTile
                icon={Sparkles}
                title="02. Classify & Score"
                desc="6-block Hinglish prompts emit typed JSON and route <70% confidence to humans."
              />
              <FeatureTile
                icon={CheckCircle2}
                title="03. Formula Recount"
                desc="Exports live Excel COUNTIF & COUNTIFS sheets with zero mismatch tolerance."
              />
              <FeatureTile
                icon={Layers}
                title="04. Rank & Reply"
                desc="Identifies top defects per artisan group and drafts policy-safe customer replies."
              />
            </div>
          </div>
        </section>

        <footer className="border-t border-[#1F1410]/15 px-6 sm:px-10 py-3.5 flex flex-wrap items-center justify-between gap-2 text-[11px] uppercase tracking-[0.14em] text-[#6B4F43] bg-[#F3ECE0]">
          <span>ZariBazaar • Jaipur, India</span>
          <span>Artisan Collective Operations</span>
          <span>Hinglish Review Intelligence</span>
        </footer>
      </div>
    </div>
  )
}

function FeatureTile({ icon: Icon, title, desc }) {
  return (
    <div className="border-r border-b border-[#F7F2EA]/20 p-5 space-y-2">
      <Icon className="w-4 h-4 text-[#F3D5B5]" />
      <h3 className="font-editorial text-lg text-[#F7F2EA]">{title}</h3>
      <p className="text-xs text-[#F7F2EA]/80 leading-relaxed">{desc}</p>
    </div>
  )
}
