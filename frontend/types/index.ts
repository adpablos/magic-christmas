export type Character = 'santa';

export type Tone = 'warm' | 'cheerful' | 'gentle';

export type VideoStatus = 'pending' | 'processing' | 'done' | 'error' | 'failed';

export interface VideoRequest {
  character: Character;
  name: string;
  age: number;
  achievement: string;
  wish: string;
  email: string;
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

export interface VideoJob {
  job_id: string;
  status: VideoStatus;
  video_url?: string;
  error_message?: string;
  created_at?: string;
  completed_at?: string;
  request_data?: VideoRequest;
}
