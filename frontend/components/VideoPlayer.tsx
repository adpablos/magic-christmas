'use client';

import { VideoStatusResponse } from '@/types';

interface VideoPlayerProps {
  status: VideoStatusResponse;
  onReset: () => void;
}

export default function VideoPlayer({ status, onReset }: VideoPlayerProps) {
  if (status.status === 'error') {
    return (
      <section className="magic-section w-full max-w-4xl mx-auto">
        <div className="text-center space-y-4">
          <div className="text-5xl">😔</div>
          <h2 className="text-3xl font-semibold text-red-600">
            Something went wrong
          </h2>
          <p className="text-slate-600">
            {status.error || 'There was an error generating the video. Please try again.'}
          </p>
          <button onClick={onReset} className="magic-outline-button">
            Try again
          </button>
        </div>
      </section>
    );
  }

  if (status.status === 'done' && status.video_url) {
    return (
      <section className="magic-section w-full max-w-4xl mx-auto">
        <div className="text-center space-y-6">
          <div className="text-5xl">🎄</div>
          <h2 className="text-3xl font-semibold text-christmas-green">
            Your video is ready!
          </h2>
        </div>

        <div className="aspect-video bg-black rounded-2xl overflow-hidden mt-8 mb-8 shadow-inner">
          <video src={status.video_url} controls className="w-full h-full" autoPlay>
            Your browser does not support video playback.
          </video>
        </div>

        <div className="flex flex-wrap gap-4 justify-center">
          <a href={status.video_url} download className="magic-button px-8">
            📥 Download video
          </a>
          <button onClick={onReset} className="magic-outline-button px-8">
            Create another video
          </button>
        </div>
      </section>
    );
  }

  // Processing state
  const progress = status.progress || 0;

  return (
    <section className="magic-section w-full max-w-4xl mx-auto">
      <div className="text-center space-y-4">
        <div className="text-6xl animate-pulse">✨</div>
        <h2 className="text-3xl font-semibold text-christmas-green">
          Creating your magical video...
        </h2>
        <p className="text-slate-600">
          {status.status === 'pending' && 'Preparing the magic...'}
          {status.status === 'processing' && progress < 30 && 'Writing the personalized story...'}
          {status.status === 'processing' && progress >= 30 && progress < 60 && 'Recording Santa\'s voice...'}
          {status.status === 'processing' && progress >= 60 && 'Wrapping the final video...'}
        </p>
        <div className="w-full rounded-full bg-slate-100 h-3 overflow-hidden">
          <div
            className="h-full rounded-full bg-gradient-to-r from-christmas-green to-christmas-red transition-all duration-500"
            style={{ width: `${progress}%` }}
          />
        </div>
        <p className="text-xs uppercase tracking-[0.4em] text-slate-500">
          {progress}% ready
        </p>
      </div>
    </section>
  );
}
