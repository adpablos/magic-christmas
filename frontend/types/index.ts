export type Character = 'santa' | 'wisemen';

export type Tone = 'warm' | 'cheerful' | 'gentle';

export type VideoStatus = 'pending' | 'processing' | 'done' | 'error';

export interface VideoRequest {
  character: Character;
  name: string;
  age: number;
  achievement: string;
  wish: string;
  tone: Tone;
  message?: string;
}

export interface VideoResponse {
  job_id: string;
  status: VideoStatus;
  message: string;
}

export interface VideoStatusResponse {
  job_id: string;
  status: VideoStatus;
  video_url?: string;
  error?: string;
  progress?: number;
}
