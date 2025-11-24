import axios from 'axios';
import { VideoRequest, VideoResponse, VideoStatusResponse } from '@/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const videoApi = {
  async generateVideo(request: VideoRequest): Promise<VideoResponse> {
    const response = await api.post<VideoResponse>('/generate-video', request);
    return response.data;
  },

  async getVideoStatus(jobId: string): Promise<VideoStatusResponse> {
    const response = await api.get<VideoStatusResponse>(`/video-status/${jobId}`);
    return response.data;
  },

  async getVideo(jobId: string): Promise<import('@/types').VideoJob> {
    const response = await api.get<import('@/types').VideoJob>(`/video/${jobId}`);
    return response.data;
  },

  async pollVideoStatus(
    jobId: string,
    onUpdate?: (status: VideoStatusResponse) => void,
    maxAttempts: number = 60,
    intervalMs: number = 2000
  ): Promise<VideoStatusResponse> {
    let attempts = 0;

    while (attempts < maxAttempts) {
      const status = await this.getVideoStatus(jobId);

      if (onUpdate) {
        onUpdate(status);
      }

      if (status.status === 'done' || status.status === 'error') {
        return status;
      }

      await new Promise(resolve => setTimeout(resolve, intervalMs));
      attempts++;
    }

    throw new Error('Video generation timeout');
  },
};

export default api;
