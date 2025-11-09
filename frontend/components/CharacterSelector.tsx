'use client';

import { Character } from '@/types';

interface CharacterSelectorProps {
  selectedCharacter: Character | null;
  onSelect: (character: Character) => void;
}

export default function CharacterSelector({ selectedCharacter, onSelect }: CharacterSelectorProps) {
  return (
    <div className="w-full max-w-4xl mx-auto">
      <h2 className="text-3xl font-bold text-center mb-8 text-christmas-green">
        ¿Quién quieres que hable con tu hijo?
      </h2>

      <div className="grid md:grid-cols-2 gap-6">
        <button
          onClick={() => onSelect('santa')}
          className={`relative overflow-hidden rounded-2xl shadow-lg transition-all duration-300 transform hover:scale-105 ${
            selectedCharacter === 'santa'
              ? 'ring-4 ring-christmas-gold scale-105'
              : 'hover:shadow-2xl'
          }`}
        >
          <div className="aspect-[4/3] bg-gradient-to-br from-christmas-red to-red-900 p-8 flex flex-col items-center justify-center text-white">
            <div className="text-6xl mb-4">🎅</div>
            <h3 className="text-3xl font-bold mb-2">Santa Claus</h3>
            <p className="text-center text-sm opacity-90">
              Ho ho ho! Mensaje desde el Polo Norte
            </p>
          </div>
        </button>

        <button
          onClick={() => onSelect('wisemen')}
          className={`relative overflow-hidden rounded-2xl shadow-lg transition-all duration-300 transform hover:scale-105 ${
            selectedCharacter === 'wisemen'
              ? 'ring-4 ring-christmas-gold scale-105'
              : 'hover:shadow-2xl'
          }`}
        >
          <div className="aspect-[4/3] bg-gradient-to-br from-blue-900 to-purple-900 p-8 flex flex-col items-center justify-center text-white">
            <div className="text-6xl mb-4">👑</div>
            <h3 className="text-3xl font-bold mb-2">Los Reyes Magos</h3>
            <p className="text-center text-sm opacity-90">
              Mensaje desde Oriente con los Tres Reyes
            </p>
          </div>
        </button>
      </div>
    </div>
  );
}
