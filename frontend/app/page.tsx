'use client';

import { useState } from 'react';
import CharacterSelector from '@/components/CharacterSelector';
import VideoForm from '@/components/VideoForm';
import VideoPlayer from '@/components/VideoPlayer';
import { Character, VideoRequest, VideoStatusResponse } from '@/types';
import { videoApi } from '@/lib/api';

type Step = 'character' | 'form' | 'video';

export default function Home() {
  const [step, setStep] = useState<Step>('character');
  const [selectedCharacter, setSelectedCharacter] = useState<Character | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [videoStatus, setVideoStatus] = useState<VideoStatusResponse | null>(null);

  const handleCharacterSelect = (character: Character) => {
    setSelectedCharacter(character);
    setStep('form');
  };

  const handleFormSubmit = async (request: VideoRequest) => {
    setIsLoading(true);

    try {
      // Initiate video generation
      const response = await videoApi.generateVideo(request);

      // Move to video step
      setStep('video');

      // Set initial status
      setVideoStatus({
        job_id: response.job_id,
        status: response.status,
        progress: 0,
      });

      // Start polling for status updates
      await videoApi.pollVideoStatus(
        response.job_id,
        (status) => {
          setVideoStatus(status);
        }
      );
    } catch (error) {
      console.error('Error generating video:', error);
      setVideoStatus({
        job_id: '',
        status: 'error',
        error: 'Failed to generate video. Please try again.',
      });
      setStep('video');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setStep('character');
    setSelectedCharacter(null);
    setVideoStatus(null);
    setIsLoading(false);
  };

  return (
    <main className="min-h-screen py-12 px-4">
      <div className="container mx-auto">
        <header className="text-center mb-12">
          <h1 className="text-5xl md:text-6xl font-bold text-christmas-red mb-4">
            🎄 MagicMessage ✨
          </h1>
          <p className="text-xl text-gray-700">
            Crea videos navideños mágicos y personalizados para tus hijos
          </p>
        </header>

        {step === 'character' && (
          <CharacterSelector
            selectedCharacter={selectedCharacter}
            onSelect={handleCharacterSelect}
          />
        )}

        {step === 'form' && selectedCharacter && (
          <VideoForm
            character={selectedCharacter}
            onSubmit={handleFormSubmit}
            onBack={() => setStep('character')}
            isLoading={isLoading}
          />
        )}

        {step === 'video' && videoStatus && (
          <VideoPlayer status={videoStatus} onReset={handleReset} />
        )}

        <footer className="text-center mt-16 text-gray-600">
          <p className="text-sm">
            Hecho con ❤️ para crear momentos mágicos en Navidad
          </p>
        </footer>
      </div>
    </main>
  );
}
