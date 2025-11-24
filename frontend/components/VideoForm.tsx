'use client';

import { useState } from 'react';
import { Tone, VideoRequest } from '@/types';

interface VideoFormProps {
  onSubmit: (request: VideoRequest) => void;
  isLoading: boolean;
  className?: string;
}

const InputField = ({
  label,
  id,
  ...props
}: React.InputHTMLAttributes<HTMLInputElement> & { label: string; id: string }) => (
  <div>
    <label htmlFor={id} className="magic-label text-xs mb-1">
      {label}
    </label>
    <input id={id} className="magic-input py-2.5 text-sm" {...props} />
  </div>
);

export default function VideoForm({
  onSubmit,
  isLoading,
  className = '',
}: VideoFormProps) {
  const [formData, setFormData] = useState({
    name: '',
    age: '',
    email: '',
    achievement: '',
    wish: '',
    tone: 'warm' as Tone,
    message: '',
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    const request: VideoRequest = {
      character: 'santa',
      name: formData.name,
      age: parseInt(formData.age),
      achievement: formData.achievement,
      wish: formData.wish,
      email: formData.email,
      tone: formData.tone,
      message: formData.message || undefined,
    };

    onSubmit(request);
  };

  const handlePrefill = () => {
    setFormData({
      name: 'Emma Collins',
      age: '7',
      email: 'parent@example.com',
      achievement: 'Learned to ride her red bike all by herself',
      wish: 'A dollhouse with twinkly lights for her animal friends',
      tone: 'warm',
      message: 'Santa, remind her that Nana is cheering from the couch.',
    });
  };

  return (
    <section className={`w-full max-w-3xl ${className}`}>
      <div className="flex flex-col gap-2 mb-4">
        <div className="flex items-start justify-between gap-3">
          <div className="space-y-1">
            <p className="text-[10px] uppercase tracking-[0.3em] text-[#165B33] font-bold">
              The cozy brief
            </p>
            <h2 className="font-display text-2xl text-[#1A1A1A]">
              Tell us about your child
            </h2>
          </div>
          <button
            type="button"
            onClick={handlePrefill}
            className="rounded-full border border-[#E6E1D6] bg-[#FDFBF7] px-3 py-1.5 text-[10px] font-semibold text-[#4B5563] shadow-sm hover:border-[#D42426]/40 hover:text-[#D42426] transition-colors"
            disabled={isLoading}
          >
            Drop in an example
          </button>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <div className="grid gap-3 md:grid-cols-2">
          <InputField
            label="Child's name *"
            id="name"
            type="text"
            required
            maxLength={50}
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            placeholder="Emma"
            disabled={isLoading}
          />
          <InputField
            label="Age *"
            id="age"
            type="number"
            required
            min={1}
            max={18}
            value={formData.age}
            onChange={(e) => setFormData({ ...formData, age: e.target.value })}
            placeholder="7"
            disabled={isLoading}
          />
        </div>

        <InputField
          label="Your email *"
          id="email"
          type="email"
          required
          value={formData.email}
          onChange={(e) => setFormData({ ...formData, email: e.target.value })}
          placeholder="parent@example.com"
          disabled={isLoading}
        />

        <InputField
          label="Proud moment *"
          id="achievement"
          type="text"
          required
          maxLength={200}
          value={formData.achievement}
          onChange={(e) =>
            setFormData({ ...formData, achievement: e.target.value })
          }
          placeholder="Learned to ride a bike without training wheels"
          disabled={isLoading}
        />

        <InputField
          label="Christmas wish *"
          id="wish"
          type="text"
          required
          maxLength={200}
          value={formData.wish}
          onChange={(e) => setFormData({ ...formData, wish: e.target.value })}
          placeholder="Dreams of a dollhouse with twinkly lights"
          disabled={isLoading}
        />

        <div className="grid gap-3 md:grid-cols-2">
          <div>
            <label htmlFor="tone" className="magic-label text-xs mb-1">
              Message tone
            </label>
            <div className="relative">
              <select
                id="tone"
                value={formData.tone}
                onChange={(e) =>
                  setFormData({ ...formData, tone: e.target.value as Tone })
                }
                className="magic-input appearance-none py-2.5 text-sm"
                disabled={isLoading}
              >
                <option value="warm">Warm and caring</option>
                <option value="cheerful">Cheerful and jolly</option>
                <option value="gentle">Gentle and tender</option>
              </select>
              <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-4 text-[#4B5563]">
                <svg
                  className="h-4 w-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth="2"
                    d="M19 9l-7 7-7-7"
                  />
                </svg>
              </div>
            </div>
          </div>
        </div>

        <div>
          <label htmlFor="message" className="magic-label text-xs mb-1">
            Special note (optional)
          </label>
          <textarea
            id="message"
            maxLength={500}
            rows={2}
            value={formData.message}
            onChange={(e) =>
              setFormData({ ...formData, message: e.target.value })
            }
            className="magic-input min-h-[60px] py-2 text-sm"
            placeholder="Anything Santa should whisper?"
            disabled={isLoading}
          />
        </div>

        <div className="pt-2">
          <button
            type="submit"
            disabled={isLoading}
            className="magic-button w-full text-base py-3 group"
          >
            {isLoading ? (
              <span className="flex items-center gap-2">
                <span className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></span>
                Creating magic...
              </span>
            ) : (
              <span className="flex items-center gap-2">
                ✨ Create the video
                <span className="group-hover:translate-x-1 transition-transform">
                  →
                </span>
              </span>
            )}
          </button>
        </div>
      </form>
    </section>
  );
}