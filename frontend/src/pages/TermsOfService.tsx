// ═══════════════════════════════════════════════════════════
// reBorn_i — Terms of Service Page
// ═══════════════════════════════════════════════════════════

import { Link } from 'react-router-dom';
import { ArrowLeft, Flower2, FileText, CheckCircle2, AlertTriangle, Scale, Mail } from 'lucide-react';

export default function TermsOfService() {
  const lastUpdated = "November 15, 2026";

  return (
    <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8" style={{ background: 'var(--bg)', color: 'var(--text)' }}>
      <div className="max-w-4xl mx-auto">
        {/* Navigation / Header */}
        <div className="flex items-center justify-between mb-8 pb-4 border-b" style={{ borderColor: 'var(--border)' }}>
          <Link to="/" className="inline-flex items-center gap-2 text-sm font-bold text-warm-600 hover:text-warm-700 transition">
            <ArrowLeft className="w-4 h-4" />
            Back to Home
          </Link>
          <div className="flex items-center gap-2">
            <Flower2 className="w-5 h-5 text-warm-500" />
            <span className="font-display font-extrabold text-lg gradient-text-warm">reBorn_i</span>
          </div>
        </div>

        {/* Content Card */}
        <div className="bg-white rounded-3xl p-8 sm:p-12 shadow-sm border" style={{ borderColor: 'var(--border)' }}>
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 rounded-2xl bg-warm-100 text-warm-600">
              <FileText className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-3xl font-display font-extrabold text-bark">Terms of Service</h1>
              <p className="text-xs text-dusk mt-1">Last Updated: {lastUpdated}</p>
            </div>
          </div>

          <p className="text-sm leading-relaxed text-bark/80 my-6">
            Welcome to <strong>reBorn_i</strong>. These Terms of Service ("Terms") govern your access to and use of the website and services located at{' '}
            <a href="https://re-born-i.vercel.app" className="text-warm-600 underline font-semibold">https://re-born-i.vercel.app</a> ("Platform", "Service", "we", "us", or "our").
            By accessing or using reBorn_i, you agree to be bound by these Terms. If you do not agree, do not access or use our Service.
          </p>

          <hr className="my-8" style={{ borderColor: 'var(--border)' }} />

          {/* Section 1 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-warm-500" /> 1. Description of Service
            </h2>
            <p className="text-sm leading-relaxed text-bark/80">
              reBorn_i provides an AI-powered career analytics and reinvention platform. Services include deterministic resume scoring, rejection risk prediction, job market demand insights, career simulations, hiring pipeline survival estimation, interview preparation, and action plans ("Blueprints").
            </p>
          </section>

          {/* Section 2 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark flex items-center gap-2">
              <Scale className="w-5 h-5 text-warm-500" /> 2. User Accounts & Registration
            </h2>
            <div className="space-y-3 text-sm leading-relaxed text-bark/80">
              <p>
                To access features of the platform, you must register for an account using your email address or Google OAuth sign-in. You represent that the information you provide is accurate and complete.
              </p>
              <p>
                You are responsible for safeguarding your login credentials and for all activities that occur under your account. You agree to notify us immediately of any unauthorized access or security breach.
              </p>
            </div>
          </section>

          {/* Section 3 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark">3. Acceptable Use Policy</h2>
            <p className="text-sm leading-relaxed text-bark/80">When using reBorn_i, you agree not to:</p>
            <ul className="list-disc pl-5 space-y-1 text-sm text-bark/80">
              <li>Upload malicious files, viruses, or attempts at prompt injection attacks.</li>
              <li>Scrape, crawl, or attempt unauthorized reverse-engineering of the platform or APIs.</li>
              <li>Impersonate any person or entity or provide false information.</li>
              <li>Use the service for any illegal or unauthorized purpose in violation of applicable laws.</li>
            </ul>
          </section>

          {/* Section 4 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark">4. Subscriptions & Payments</h2>
            <p className="text-sm leading-relaxed text-bark/80">
              reBorn_i offers free and premium tier subscriptions ("Pro"). Paid subscriptions grant access to advanced modules (such as full diagnosis breakdowns, what-if simulations, and custom blueprints). Payments are processed through secure third-party payment gateways (Razorpay). Fees are clearly disclosed before checkout and are non-refundable except where required by law.
            </p>
          </section>

          {/* Section 5 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-warm-500" /> 5. Disclaimer of Warranties & Employment
            </h2>
            <div className="p-6 rounded-2xl bg-amber-50/60 border border-amber-200 text-sm leading-relaxed text-bark/80">
              <p className="font-semibold text-amber-900 mb-2">Advisory Analytics Disclaimer:</p>
              <p>
                All rejection risk calculations, hiring pipeline probabilities, and blueprints generated by reBorn_i are analytical and advisory simulations designed to assist personal career development.
              </p>
              <p className="mt-2">
                reBorn_i does not guarantee employment, interview invitations, or job offers from any employer or recruitment process. The platform is provided on an <strong>"AS IS"</strong> and <strong>"AS AVAILABLE"</strong> basis without warranties of any kind.
              </p>
            </div>
          </section>

          {/* Section 6 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark">6. Intellectual Property</h2>
            <p className="text-sm leading-relaxed text-bark/80">
              The platform code, UI design, branding, algorithms, and content are the proprietary property of reBorn_i. You retain full ownership of any resume files and job application notes you upload to your private account.
            </p>
          </section>

          {/* Section 7 */}
          <section className="space-y-4">
            <h2 className="text-xl font-bold text-bark flex items-center gap-2">
              <Mail className="w-5 h-5 text-warm-500" /> 7. Contact Us
            </h2>
            <p className="text-sm leading-relaxed text-bark/80">
              For questions regarding these Terms of Service, please reach out to us:
            </p>
            <div className="p-4 rounded-xl bg-warm-50 border border-warm-100 text-sm">
              <p className="font-bold text-bark">reBorn_i Inquiries</p>
              <p className="text-dusk">Email: <a href="mailto:stargroupssk@gmail.com" className="text-warm-600 underline font-semibold">stargroupssk@gmail.com</a></p>
              <p className="text-dusk">Website: <a href="https://re-born-i.vercel.app" className="text-warm-600 underline">https://re-born-i.vercel.app</a></p>
            </div>
          </section>
        </div>

        {/* Footer */}
        <div className="text-center mt-8 text-xs text-dusk">
          &copy; {new Date().getFullYear()} reBorn_i. All rights reserved.
        </div>
      </div>
    </div>
  );
}
