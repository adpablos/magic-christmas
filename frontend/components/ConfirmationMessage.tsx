'use client';

interface ConfirmationMessageProps {
  email: string;
  onReset: () => void;
  stageLabel?: string;
  jobId?: string;
}

export default function ConfirmationMessage({ email, onReset, stageLabel, jobId }: ConfirmationMessageProps) {
  return (
    <section className="magic-section w-full max-w-3xl mx-auto">
      <div className="text-center space-y-6">
        <div className="flex items-center justify-center gap-3">
          <div className="text-5xl">✨</div>
          <div className="text-left">
            <p className="text-xs uppercase tracking-[0.32em] text-christmas-green/80">
              Magic in progress
            </p>
            <h2 className="text-3xl font-semibold text-slate-900 mt-1">
              Santa is recording the message
            </h2>
          </div>
        </div>

        <div className="rounded-2xl border border-christmas-green/30 bg-christmas-green/5 p-6 text-left space-y-2">
          <p className="text-lg font-semibold text-christmas-green">
            We emailed <span className="text-slate-900">{email}</span>
          </p>
          <p className="text-slate-600">
            Keep an eye on your inbox - most videos arrive in about 10 minutes. You can always submit another request while you wait.
          </p>
          {stageLabel && (
            <p className="text-sm text-slate-600">
              Current stage: <span className="font-semibold text-slate-800">{stageLabel}</span>
            </p>
          )}
          {jobId && (
            <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Request ID · {jobId}</p>
          )}
        </div>

        <div className="grid gap-4 md:grid-cols-3 text-left">
          {[
            'Story elves charm the details you shared.',
            'Santa warms up and records their message.',
            'Our video pixies wrap everything with sparkle.',
          ].map((item) => (
            <div key={item} className="rounded-2xl border border-white/60 bg-white/80 p-4 text-sm text-slate-600 shadow-inner">
              {item}
            </div>
          ))}
        </div>

        <p className="text-sm text-slate-500">
          Feel free to close this page. We&apos;ll send the video link automatically when it&apos;s ready.
        </p>

        <button onClick={onReset} className="magic-outline-button">
          Create another video
        </button>
      </div>
    </section>
  );
}
