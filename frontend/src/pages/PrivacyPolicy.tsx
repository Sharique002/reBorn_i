// ═══════════════════════════════════════════════════════════
// reBorn_i — Privacy Policy Page
// ═══════════════════════════════════════════════════════════

import { Link } from 'react-router-dom';
import { ArrowLeft, Flower2, Shield, Lock, Eye, Trash2, Mail } from 'lucide-react';

export default function PrivacyPolicy() {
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
              <Shield className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-3xl font-display font-extrabold text-bark">Privacy Policy</h1>
              <p className="text-xs text-dusk mt-1">Last Updated: {lastUpdated}</p>
            </div>
          </div>

          <p className="text-sm leading-relaxed text-bark/80 my-6">
            Welcome to <strong>reBorn_i</strong> ("we", "our", or "us"). We are committed to protecting your privacy and ensuring your personal data is handled securely and transparently. This Privacy Policy explains how we collect, use, disclose, and safeguard your information when you visit and use our website at{' '}
            <a href="https://re-born-i.vercel.app" className="text-warm-600 underline font-semibold">https://re-born-i.vercel.app</a>.
          </p>

          <hr className="my-8" style={{ borderColor: 'var(--border)' }} />

          {/* Section 1 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark flex items-center gap-2">
              <Eye className="w-5 h-5 text-warm-500" /> 1. Information We Collect
            </h2>
            <div className="space-y-3 text-sm leading-relaxed text-bark/80">
              <p>
                <strong>Account Information:</strong> When you register or log in, we collect your name, email address, and encrypted credentials. If you choose to sign in using Google OAuth, we receive your verified email address, full name, and avatar picture provided by Google.
              </p>
              <p>
                <strong>Resume and Career Data:</strong> When using our features, you may upload your resume (PDF format) and paste job descriptions. This data is extracted and analyzed solely to compute your rejection risk score, skill gap evaluation, and career reinvention action plans.
              </p>
              <p>
                <strong>Job Application Tracking:</strong> When using our Application Tracker, you may record company names, job titles, and interview pipeline stages.
              </p>
              <p>
                <strong>Technical and Usage Data:</strong> We automatically collect standard technical data such as browser type, device information, and interaction timestamps to ensure security, prevent abuse, and optimize platform performance.
              </p>
            </div>
          </section>

          {/* Section 2 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark flex items-center gap-2">
              <Lock className="w-5 h-5 text-warm-500" /> 2. Google OAuth & API Limited Use Disclosure
            </h2>
            <div className="space-y-3 text-sm leading-relaxed text-bark/80 bg-warm-50/50 p-6 rounded-2xl border border-warm-100">
              <p>
                reBorn_i uses Google Identity Services (OAuth 2.0) solely for authenticating users into their accounts securely.
              </p>
              <p>
                <strong>Limited Use Notice:</strong> reBorn_i’s use and transfer to any other app of information received from Google APIs will adhere to the{' '}
                <a 
                  href="https://developers.google.com/terms/api-services-user-data-policy" 
                  target="_blank" 
                  rel="noopener noreferrer" 
                  className="text-warm-600 underline font-semibold"
                >
                  Google API Services User Data Policy
                </a>, including the Limited Use requirements.
              </p>
              <ul className="list-disc pl-5 space-y-1 text-sm">
                <li>We only request basic profile permissions (email, full name, profile picture).</li>
                <li>We do not sell, rent, or transfer your Google user data to third parties or advertising brokers.</li>
                <li>We do not use Google user data for serving personalized advertising.</li>
                <li>We only use this data to provide and improve user-facing features on reBorn_i.</li>
              </ul>
            </div>
          </section>

          {/* Section 3 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark">3. How We Use Your Information</h2>
            <ul className="list-disc pl-5 space-y-2 text-sm leading-relaxed text-bark/80">
              <li>To provide, maintain, and improve our AI career analysis platform.</li>
              <li>To compute deterministic rejection risk scores and generate customized 30/90-day reinvention blueprints.</li>
              <li>To authenticate your identity, prevent fraud, and manage subscriptions.</li>
              <li>To communicate with you regarding service updates, security notices, and customer support.</li>
            </ul>
          </section>

          {/* Section 4 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark">4. Data Storage and Security</h2>
            <p className="text-sm leading-relaxed text-bark/80">
              We implement industry-standard security safeguards to protect your personal data, including HTTPS/TLS encryption in transit, cryptographic password hashing (bcrypt), and secure token-based authentication (JWT). Uploaded resumes are securely processed and are never publicly accessible.
            </p>
          </section>

          {/* Section 5 */}
          <section className="space-y-4 mb-8">
            <h2 className="text-xl font-bold text-bark flex items-center gap-2">
              <Trash2 className="w-5 h-5 text-warm-500" /> 5. Data Retention & Your Rights
            </h2>
            <p className="text-sm leading-relaxed text-bark/80">
              You retain full ownership of your data. You may review, modify, or permanently delete your resumes, application tracking entries, or entire user account at any time directly through your Profile settings or by emailing our support team. Upon receiving a deletion request, your personal data is purged from our active databases.
            </p>
          </section>

          {/* Section 6 */}
          <section className="space-y-4">
            <h2 className="text-xl font-bold text-bark flex items-center gap-2">
              <Mail className="w-5 h-5 text-warm-500" /> 6. Contact Us
            </h2>
            <p className="text-sm leading-relaxed text-bark/80">
              If you have any questions, concerns, or requests regarding this Privacy Policy or your data privacy, please contact us at:
            </p>
            <div className="p-4 rounded-xl bg-warm-50 border border-warm-100 text-sm">
              <p className="font-bold text-bark">reBorn_i Support</p>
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
