'use client';

import { useState } from 'react';
import VideoForm from '@/components/VideoForm';
import ConfirmationMessage from '@/components/ConfirmationMessage';
import { VideoRequest } from '@/types';
import { videoApi } from '@/lib/api';

type Step = 'form' | 'confirmation' | 'error';

const FAQS = [
  {
    question: 'How long does a real video take?',
    answer:
      "Most arrive in around 10 minutes. You'll get a confirmation email right away and a download link when Santa is done.",
  },
  {
    question: 'What should I share?',
    answer:
      'Keep it simple: a name, age, one proud moment, and a wish. Add an optional whisper for Santa if someone special should be mentioned.',
  },
  {
    question: 'Is it really free?',
    answer:
      'Yes! We want to spread some holiday cheer. Enjoy your personalized video from Santa.',
  },
];

const BackgroundDecoration = () => (
  <div className="pointer-events-none absolute inset-0 z-0 overflow-hidden">
    <div className="absolute -left-40 -top-40 h-[800px] w-[800px] rounded-full bg-[#D42426]/5 blur-3xl animate-float" />
    <div
      className="absolute -right-20 top-40 h-[600px] w-[600px] rounded-full bg-[#165B33]/5 blur-3xl animate-float"
      style={{ animationDelay: '2s' }}
    />
    <div className="absolute bottom-0 left-1/2 h-[500px] w-[1000px] -translate-x-1/2 translate-y-1/4 rounded-full bg-[#F8B229]/10 blur-3xl" />
  </div>
);

export default function Home() {
  const [step, setStep] = useState<Step>('form');
  const [isLoading, setIsLoading] = useState(false);
  const [userEmail, setUserEmail] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const [openFaq, setOpenFaq] = useState<number | null>(null);

  const handleFormSubmit = async (request: VideoRequest) => {
    setIsLoading(true);
    setUserEmail(request.email);
    setErrorMessage('');

    try {
      await videoApi.generateVideo(request);
      setStep('confirmation');
    } catch (error) {
      console.error('Error generating video:', error);
      setErrorMessage('Failed to generate video. Please try again.');
      setStep('error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setStep('form');
    setUserEmail('');
    setErrorMessage('');
    setIsLoading(false);
  };

  return (
    <main className="relative min-h-screen overflow-hidden flex flex-col">
      <BackgroundDecoration />

      <div className="relative z-10 mx-auto max-w-7xl px-6 lg:px-8 flex-grow w-full py-8 lg:py-12">
        <div className="grid lg:grid-cols-2 gap-12 items-start lg:mt-8">
          {/* Left Column: Hero Content */}
          <div className="space-y-8 text-center lg:text-left lg:sticky lg:top-8">
            <div className="inline-flex items-center gap-2 rounded-full border border-[#D42426]/20 bg-white/80 px-4 py-1.5 backdrop-blur-sm shadow-sm">
              <span className="h-2 w-2 rounded-full bg-[#D42426] animate-pulse" />
              <span className="text-xs font-bold uppercase tracking-widest text-[#165B33]">
                North Pole Studio
              </span>
            </div>

            <div className="space-y-6">
              <h1 className="font-display text-5xl md:text-6xl lg:text-7xl leading-[1.1] text-[#1A1A1A] tracking-tight">
                Keep the <br />
                <span className="text-[#D42426] relative inline-block">
                  magic alive.
                  <svg
                    className="absolute -bottom-2 left-0 w-full h-3 text-[#F8B229]/40 -z-10"
                    viewBox="0 0 100 10"
                    preserveAspectRatio="none"
                  >
                    <path
                      d="M0 5 Q 50 10 100 5"
                      stroke="currentColor"
                      strokeWidth="8"
                      fill="none"
                    />
                  </svg>
                </span>
              </h1>
              <p className="text-xl text-[#4B5563] leading-relaxed font-light max-w-2xl mx-auto lg:mx-0">
                A personalized video from Santa that proves he knows them. <br />
                Create a moment of wonder in minutes.
              </p>
            </div>

            {/* FAQ Accordion */}
            <div className="max-w-md mx-auto lg:mx-0 pt-4">
              <p className="text-xs font-bold uppercase tracking-widest text-[#165B33] mb-4">
                Common Questions
              </p>
              <div className="space-y-2">
                {FAQS.map((item, index) => (
                  <div
                    key={index}
                    className="border-b border-[#E6E1D6]/50 last:border-0"
                  >
                    <button
                      onClick={() =>
                        setOpenFaq(openFaq === index ? null : index)
                      }
                      className="flex w-full items-center justify-between py-2 text-left text-sm font-medium text-[#1A1A1A] hover:text-[#D42426] transition-colors"
                    >
                      <span>{item.question}</span>
                      <span
                        className={`ml-4 transform transition-transform duration-200 ${
                          openFaq === index ? 'rotate-180' : ''
                        }`}
                      >
                        ↓
                      </span>
                    </button>
                    <div
                      className={`overflow-hidden transition-all duration-300 ease-in-out ${
                        openFaq === index
                          ? 'max-h-40 opacity-100 mb-4'
                          : 'max-h-0 opacity-0'
                      }`}
                    >
                      <p className="text-sm text-[#4B5563] leading-relaxed pr-4">
                        {item.answer}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right Column: Form */}
          <div className="relative w-full max-w-xl mx-auto lg:mx-0 lg:ml-auto">
            <div className="absolute -inset-4 bg-gradient-to-b from-[#D42426]/5 to-[#165B33]/5 rounded-[2.5rem] -z-10 blur-xl" />

            {step === 'form' && (
              <div className="magic-card p-5 md:p-6 bg-white shadow-xl shadow-[#165B33]/5">
                <VideoForm
                  onSubmit={handleFormSubmit}
                  isLoading={isLoading}
                  className="mx-auto"
                />
              </div>
            )}

            {step === 'confirmation' && (
              <ConfirmationMessage email={userEmail} onReset={handleReset} />
            )}

            {step === 'error' && (
              <section className="magic-card p-12 text-center space-y-6 border-[#D42426]/20 bg-[#FEF2F2]">
                <div className="text-6xl animate-bounce">🎁</div>
                <div className="space-y-3">
                  <h2 className="font-display text-3xl text-[#D42426]">
                    Something went wrong
                  </h2>
                  <p className="text-[#4B5563] text-lg">{errorMessage}</p>
                </div>
                <button
                  onClick={handleReset}
                  className="magic-outline-button border-[#D42426]/30 text-[#D42426] hover:bg-[#D42426]/5 mt-4"
                >
                  Try again
                </button>
              </section>
            )}
          </div>
        </div>
      </div>

      <footer className="relative z-10 w-full text-center border-t border-[#E6E1D6] py-8 mt-auto">
        <p className="text-[#9CA3AF] text-xs">
          © {new Date().getFullYear()} Magic Christmas · Crafted with care for
          magical memories.
        </p>
      </footer>
    </main>
  );
}