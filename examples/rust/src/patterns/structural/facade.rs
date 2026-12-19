pub struct AudioExtractor;

impl AudioExtractor {
    pub fn extract_audio(&self, filename: &str) -> String {
        format!("audio_stream_from_{}", filename)
    }
}

pub struct VideoDecoder;

impl VideoDecoder {
    pub fn decode_video(&self, filename: &str) -> String {
        format!("decoded_frames_from_{}", filename)
    }
}

pub struct MediaEncoder;

impl MediaEncoder {
    pub fn encode(&self, video_stream: &str, audio_stream: &str, format: &str) -> String {
        format!(
            "encoded_media[{}]({},{})",
            format, video_stream, audio_stream
        )
    }
}

pub struct MediaConverterFacade {
    audio_extractor: AudioExtractor,
    video_decoder: VideoDecoder,
    encoder: MediaEncoder,
}

impl Default for MediaConverterFacade {
    fn default() -> Self {
        Self::new()
    }
}

impl MediaConverterFacade {
    pub fn new() -> Self {
        Self {
            audio_extractor: AudioExtractor,
            video_decoder: VideoDecoder,
            encoder: MediaEncoder,
        }
    }

    pub fn convert(&self, filename: &str, target_format: &str) -> String {
        let audio = self.audio_extractor.extract_audio(filename);
        let video = self.video_decoder.decode_video(filename);
        self.encoder.encode(&video, &audio, target_format)
    }
}
