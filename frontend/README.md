# MagicMessage Frontend

Next.js frontend for MagicMessage - AI-powered personalized Christmas video generation.

## Features

- Character selection (Santa Claus or Three Wise Men)
- Guided form for child details
- Real-time video generation progress tracking
- Video preview and download
- Responsive design with Tailwind CSS
- TypeScript for type safety

## Prerequisites

- Node.js 18+
- Backend API running (see `../backend/README.md`)

## Getting Started

1. Install dependencies:
```bash
npm install
```

2. Set up environment variables:
```bash
cp .env.example .env.local
# Edit .env.local with your backend API URL
```

3. Run the development server:
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Environment Variables

Create a `.env.local` file:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

For production, set this to your deployed backend URL.

## Project Structure

```
frontend/
├── app/              # Next.js app router pages
│   ├── layout.tsx   # Root layout
│   ├── page.tsx     # Home page
│   └── globals.css  # Global styles
├── components/       # React components
│   ├── CharacterSelector.tsx
│   ├── VideoForm.tsx
│   └── VideoPlayer.tsx
├── lib/             # Utilities
│   └── api.ts       # API client
├── types/           # TypeScript types
│   └── index.ts
└── public/          # Static assets
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm start` - Start production server
- `npm run lint` - Run ESLint

## Deployment

### Vercel (Recommended)

1. Push your code to GitHub
2. Import project in Vercel
3. Set environment variables:
   - `NEXT_PUBLIC_API_URL`: Your backend API URL
4. Deploy

Vercel will automatically:
- Detect Next.js
- Install dependencies
- Build and deploy

## Technologies

- Next.js 14 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- Axios for API calls

## User Flow

1. **Character Selection**: User chooses Santa Claus or Three Wise Men
2. **Form Input**: User fills in child details (name, age, achievement, wish)
3. **Video Generation**: System generates personalized video
4. **Progress Tracking**: Real-time updates on video generation status
5. **Video Delivery**: Preview and download final video

## Styling

The application uses a Christmas-themed color palette:
- Red: `#C41E3A`
- Green: `#165B33`
- Gold: `#FFD700`

Tailwind CSS is configured with custom Christmas colors in `tailwind.config.ts`.

## Contributing

This is a private project for personal use.

## License

Private - All rights reserved
