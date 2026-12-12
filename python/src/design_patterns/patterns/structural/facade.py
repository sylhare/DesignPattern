from typing import Optional


class AudioExtractor:
    def extract_audio(self, filename: str) -> str:
        return f"audio_stream_from_{filename}"


class VideoDecoder:
    def decode_video(self, filename: str) -> str:
        return f"decoded_frames_from_{filename}"


class MediaEncoder:
    def encode(self, video_stream: str, audio_stream: str, target_format: str) -> str:
        return f"encoded_media[{target_format}]({video_stream},{audio_stream})"


class MediaConverterFacade:
    def __init__(
        self,
        audio_extractor: Optional[AudioExtractor] = None,
        video_decoder: Optional[VideoDecoder] = None,
        encoder: Optional[MediaEncoder] = None,
    ) -> None:
        self._audio_extractor = audio_extractor or AudioExtractor()
        self._video_decoder = video_decoder or VideoDecoder()
        self._encoder = encoder or MediaEncoder()

    def convert(self, filename: str, target_format: str) -> str:
        audio = self._audio_extractor.extract_audio(filename)
        video = self._video_decoder.decode_video(filename)
        return self._encoder.encode(video, audio, target_format)
