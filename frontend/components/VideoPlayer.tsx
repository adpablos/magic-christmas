'use client';

import { VideoStatusResponse } from '@/types';

interface VideoPlayerProps {
  status: VideoStatusResponse;
  onReset: () => void;
}

export default function VideoPlayer({ status, onReset }: VideoPlayerProps) {
  if (status.status === 'error') {
    return (
      <div className="w-full max-w-4xl mx-auto">
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <div className="text-center">
            <div className="text-6xl mb-4">😔</div>
            <h2 className="text-3xl font-bold text-red-600 mb-4">
              Algo salió mal
            </h2>
            <p className="text-gray-600 mb-6">
              {status.error || 'Hubo un error al generar el video. Por favor, inténtalo de nuevo.'}
            </p>
            <button
              onClick={onReset}
              className="bg-christmas-green hover:bg-green-700 text-white font-bold py-3 px-8 rounded-lg transition-colors"
            >
              Intentar de nuevo
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (status.status === 'done' && status.video_url) {
    return (
      <div className="w-full max-w-4xl mx-auto">
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <h2 className="text-3xl font-bold text-center mb-6 text-christmas-green">
            ¡Tu video está listo! 🎄
          </h2>

          <div className="aspect-video bg-black rounded-lg overflow-hidden mb-6">
            <video
              src={status.video_url}
              controls
              className="w-full h-full"
              autoPlay
            >
              Tu navegador no soporta la reproducción de videos.
            </video>
          </div>

          <div className="flex gap-4 justify-center">
            <a
              href={status.video_url}
              download
              className="bg-christmas-red hover:bg-red-700 text-white font-bold py-3 px-8 rounded-lg transition-colors"
            >
              📥 Descargar Video
            </a>
            <button
              onClick={onReset}
              className="bg-christmas-green hover:bg-green-700 text-white font-bold py-3 px-8 rounded-lg transition-colors"
            >
              Crear otro video
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Processing state
  const progress = status.progress || 0;

  return (
    <div className="w-full max-w-4xl mx-auto">
      <div className="bg-white rounded-2xl shadow-xl p-8">
        <div className="text-center">
          <div className="text-6xl mb-4 animate-bounce">✨</div>
          <h2 className="text-3xl font-bold text-christmas-green mb-4">
            Creando tu video mágico...
          </h2>
          <p className="text-gray-600 mb-6">
            {status.status === 'pending' && 'Preparando la magia...'}
            {status.status === 'processing' && progress < 30 && 'Escribiendo el mensaje personalizado...'}
            {status.status === 'processing' && progress >= 30 && progress < 60 && 'Grabando la voz mágica...'}
            {status.status === 'processing' && progress >= 60 && 'Creando el video final...'}
          </p>

          <div className="w-full bg-gray-200 rounded-full h-4 mb-4 overflow-hidden">
            <div
              className="bg-gradient-to-r from-christmas-green to-christmas-red h-full transition-all duration-500 rounded-full"
              style={{ width: `${progress}%` }}
            />
          </div>

          <p className="text-sm text-gray-500">
            {progress}% completado
          </p>
        </div>
      </div>
    </div>
  );
}
