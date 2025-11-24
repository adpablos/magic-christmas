'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { videoApi } from '@/lib/api';
import { VideoJob } from '@/types';

export default function VideoPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = params.id as string;

  const [videoData, setVideoData] = useState<VideoJob | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchVideo = async () => {
      try {
        const data = await videoApi.getVideo(jobId);
        setVideoData(data);
        setLoading(false);

        if (data.status === 'processing' || data.status === 'pending') {
          setTimeout(fetchVideo, 5000);
        }
      } catch (err: unknown) {
        console.error('Error fetching video:', err);
        // Check if error is 404 (if generic axios error) or other
        setError('Error loading video');
        setLoading(false);
      }
    };

    if (jobId) {
      fetchVideo();
    }
  }, [jobId]);

  const childName = videoData?.request_data?.name || 'your child';

  const renderContent = () => {
    if (loading) {
      return (
        <section className="magic-section text-center space-y-4">
          <div className="flex justify-center">
            <div className="h-14 w-14 animate-spin rounded-full border-4 border-christmas-green/30 border-t-christmas-green" />
          </div>
          <h2 className="text-2xl font-semibold text-slate-900">
            Loading video...
          </h2>
          <p className="text-slate-600">
            Please hold tight while we fetch the latest update.
          </p>
        </section>
      );
    }

    if (error || !videoData) {
      return (
        <section className="magic-section text-center space-y-4">
          <div className="text-5xl">❌</div>
          <h2 className="text-3xl font-semibold text-slate-900">
            {error || 'Video not found'}
          </h2>
          <p className="text-slate-600">
            We couldn't find the video you're looking for.
          </p>
          <button
            onClick={() => router.push('/')}
            className="magic-outline-button"
          >
            Back to home
          </button>
        </section>
      );
    }

    if (
      videoData.status === 'processing' ||
      videoData.status === 'pending'
    ) {
      return (
        <section className="magic-section text-center space-y-6">
          <div className="text-5xl animate-pulse">✨</div>
          <h2 className="text-3xl font-semibold text-christmas-green">
            Santa is recording {childName}'s greeting
          </h2>
          <p className="text-slate-600">
            This usually takes about 10 minutes. We'll email you automatically as
            soon as the video arrives.
          </p>
          <div className="grid gap-4 md:grid-cols-3 text-left">
            {[
              'Story elves polish every detail you shared.',
              'Santa warms up his voice and records the message.',
              'Video pixies stitch the final scene with sparkle.',
            ].map((item) => (
              <div
                key={item}
                className="rounded-2xl border border-white/50 bg-white/80 p-4 text-sm text-slate-600 shadow-inner"
              >
                {item}
              </div>
            ))}
          </div>
          <div className="text-xs uppercase tracking-[0.4em] text-slate-500">
            Request ID · {jobId}
          </div>
          <button
            onClick={() => window.location.reload()}
            className="magic-outline-button"
          >
            Refresh status
          </button>
        </section>
      );
    }

    if (videoData.status === 'failed') {
      return (
        <section className="magic-section text-center space-y-4">
          <div className="text-5xl">⚠️</div>
          <h2 className="text-3xl font-semibold text-red-600">
            We hit a snowdrift
          </h2>
          <p className="text-slate-600">
            We couldn't finish the video for {childName}. Please try again or let
            us know so we can help.
          </p>
          {videoData.error_message && (
            <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-left text-sm text-red-700">
              <strong>Error:</strong> {videoData.error_message}
            </div>
          )}
          <div className="flex flex-wrap justify-center gap-4">
            <button
              onClick={() => router.push('/')}
              className="magic-button px-8"
            >
              Try again
            </button>
            <a
              href={`mailto:support@magicmessage.com?subject=Video%20help%20-%20${jobId}`}
              className="magic-outline-button"
            >
              Contact support
            </a>
          </div>
        </section>
      );
    }

    if (videoData.status === 'done' && videoData.video_url) {
      return (
        <section className="magic-section space-y-6">
          <div className="text-center space-y-2">
            <div className="text-5xl">🎄</div>
            <h2 className="text-3xl font-semibold text-christmas-green">
              Your video for {childName} is ready
            </h2>
            <p className="text-slate-600">
              Share it right away or download it for later.
            </p>
          </div>

          <div className="rounded-2xl bg-black/90 aspect-video overflow-hidden shadow-inner">
            <video
              controls
              className="h-full w-full rounded-2xl"
              poster="/christmas-poster.jpg"
            >
              <source src={videoData.video_url} type="video/mp4" />
              Your browser does not support the video element.
            </video>
          </div>

          <div className="flex flex-wrap gap-4 justify-center">
            <a
              href={videoData.video_url}
              download={`video-${childName}-christmas.mp4`}
              className="magic-button px-8"
            >
              ⬇️ Download video
            </a>
            <button
              onClick={() => router.push('/')}
              className="magic-outline-button px-8"
            >
              Create another video
            </button>
          </div>

          <div className="rounded-2xl border border-white/50 bg-white/80 p-4 text-center text-sm text-slate-600">
            <p>This link stays active for 30 days.</p>
            <p className="mt-1 uppercase tracking-[0.4em] text-xs text-slate-500">
              Request ID · {jobId}
            </p>
            {videoData.completed_at && (
              <p className="mt-1">
                Completed on{' '}
                {new Date(videoData.completed_at).toLocaleString('en-US')}
              </p>
            )}
          </div>
        </section>
      );
    }

    // Fallback / Processing final details
    return (
      <section className="magic-section text-center space-y-4">
        <div className="text-5xl">ℹ️</div>
        <h2 className="text-2xl font-semibold text-slate-900">
          Status updated
        </h2>
        <p className="text-slate-600">
          We're processing the final video details. Please refresh the page in a
          moment.
        </p>
        <button
          onClick={() => window.location.reload()}
          className="magic-outline-button"
        >
          Refresh status
        </button>
      </section>
    );
  };

  return (
    <main className="relative min-h-screen overflow-hidden pt-12 pb-16">
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute -left-10 top-20 h-72 w-72 rounded-full bg-christmas-green/10 blur-3xl" />
        <div className="absolute right-0 top-0 h-56 w-56 rounded-full bg-christmas-red/10 blur-3xl" />
      </div>

      <div className="relative z-10 mx-auto flex max-w-4xl flex-col gap-10 px-4">
        <div className="text-center space-y-3">
          <span className="magic-pill justify-center">Magic Christmas</span>
          <h1 className="text-3xl font-semibold text-slate-900">
            Video request status
          </h1>
          <p className="text-sm text-slate-500">
            Keep this page bookmarked or use the link from your email at any
            time.
          </p>
        </div>

        {renderContent()}

        <p className="text-center text-xs text-slate-500">
          Need help? Email{' '}
          <a
            href="mailto:support@magicmessage.com"
            className="text-christmas-green underline"
          >
            support@magicmessage.com
          </a>
        </p>
      </div>
    </main>
  );
}