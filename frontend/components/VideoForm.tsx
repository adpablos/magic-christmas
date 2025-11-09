'use client';

import { useState } from 'react';
import { Character, Tone, VideoRequest } from '@/types';

interface VideoFormProps {
  character: Character;
  onSubmit: (request: VideoRequest) => void;
  onBack: () => void;
  isLoading: boolean;
}

export default function VideoForm({ character, onSubmit, onBack, isLoading }: VideoFormProps) {
  const [formData, setFormData] = useState({
    name: '',
    age: '',
    achievement: '',
    wish: '',
    tone: 'warm' as Tone,
    message: '',
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    const request: VideoRequest = {
      character,
      name: formData.name,
      age: parseInt(formData.age),
      achievement: formData.achievement,
      wish: formData.wish,
      tone: formData.tone,
      message: formData.message || undefined,
    };

    onSubmit(request);
  };

  const characterName = character === 'santa' ? 'Santa Claus' : 'los Reyes Magos';

  return (
    <div className="w-full max-w-2xl mx-auto">
      <button
        onClick={onBack}
        className="mb-6 text-christmas-green hover:text-christmas-red transition-colors flex items-center gap-2"
        disabled={isLoading}
      >
        ← Volver a selección de personaje
      </button>

      <div className="bg-white rounded-2xl shadow-xl p-8">
        <h2 className="text-3xl font-bold text-center mb-2 text-christmas-green">
          Cuéntanos sobre tu hijo
        </h2>
        <p className="text-center text-gray-600 mb-8">
          {characterName} creará un mensaje personalizado
        </p>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
              Nombre del niño/a *
            </label>
            <input
              type="text"
              id="name"
              required
              maxLength={50}
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-christmas-green focus:border-transparent"
              placeholder="María"
              disabled={isLoading}
            />
          </div>

          <div>
            <label htmlFor="age" className="block text-sm font-medium text-gray-700 mb-2">
              Edad *
            </label>
            <input
              type="number"
              id="age"
              required
              min={1}
              max={18}
              value={formData.age}
              onChange={(e) => setFormData({ ...formData, age: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-christmas-green focus:border-transparent"
              placeholder="7"
              disabled={isLoading}
            />
          </div>

          <div>
            <label htmlFor="achievement" className="block text-sm font-medium text-gray-700 mb-2">
              ¿Qué ha conseguido este año? *
            </label>
            <input
              type="text"
              id="achievement"
              required
              maxLength={200}
              value={formData.achievement}
              onChange={(e) => setFormData({ ...formData, achievement: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-christmas-green focus:border-transparent"
              placeholder="aprendió a montar en bicicleta sin rueditas"
              disabled={isLoading}
            />
          </div>

          <div>
            <label htmlFor="wish" className="block text-sm font-medium text-gray-700 mb-2">
              ¿Qué desea para Navidad? *
            </label>
            <input
              type="text"
              id="wish"
              required
              maxLength={200}
              value={formData.wish}
              onChange={(e) => setFormData({ ...formData, wish: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-christmas-green focus:border-transparent"
              placeholder="una casa de muñecas con muebles"
              disabled={isLoading}
            />
          </div>

          <div>
            <label htmlFor="tone" className="block text-sm font-medium text-gray-700 mb-2">
              Tono del mensaje
            </label>
            <select
              id="tone"
              value={formData.tone}
              onChange={(e) => setFormData({ ...formData, tone: e.target.value as Tone })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-christmas-green focus:border-transparent"
              disabled={isLoading}
            >
              <option value="warm">Cálido</option>
              <option value="cheerful">Alegre</option>
              <option value="gentle">Tierno</option>
            </select>
          </div>

          <div>
            <label htmlFor="message" className="block text-sm font-medium text-gray-700 mb-2">
              Mensaje adicional de los padres (opcional)
            </label>
            <textarea
              id="message"
              maxLength={500}
              value={formData.message}
              onChange={(e) => setFormData({ ...formData, message: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-christmas-green focus:border-transparent"
              rows={3}
              placeholder="Ha sido muy responsable con su hermano pequeño este año"
              disabled={isLoading}
            />
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-christmas-red hover:bg-red-700 text-white font-bold py-4 px-6 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? 'Generando video mágico...' : '✨ Crear Video Mágico'}
          </button>
        </form>
      </div>
    </div>
  );
}
