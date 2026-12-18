export class AudioExtractor {
  extractAudio(file: string): string {
    return `audio_stream_from_${file}`;
  }
}

export class VideoDecoder {
  decodeVideo(file: string): string {
    return `decoded_frames_from_${file}`;
  }
}

export class MediaEncoder {
  encode(videoStream: string, audioStream: string, format: string): string {
    return `encoded_media[${format}](${videoStream},${audioStream})`;
  }
}

export class MediaConverterFacade {
  constructor(
    private readonly audioExtractor: AudioExtractor = new AudioExtractor(),
    private readonly videoDecoder: VideoDecoder = new VideoDecoder(),
    private readonly encoder: MediaEncoder = new MediaEncoder()
  ) {}

  convert(filename: string, targetFormat: string): string {
    const audio = this.audioExtractor.extractAudio(filename);
    const video = this.videoDecoder.decodeVideo(filename);
    return this.encoder.encode(video, audio, targetFormat);
  }
}
