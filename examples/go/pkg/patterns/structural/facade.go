package structural

import "fmt"

type AudioExtractor struct{}

func (a *AudioExtractor) ExtractAudio(filename string) string {
	return fmt.Sprintf("audio_stream_from_%s", filename)
}

type VideoDecoder struct{}

func (v *VideoDecoder) DecodeVideo(filename string) string {
	return fmt.Sprintf("decoded_frames_from_%s", filename)
}

type MediaEncoder struct{}

func (e *MediaEncoder) Encode(videoStream, audioStream, targetFormat string) string {
	return fmt.Sprintf("encoded_media[%s](%s,%s)", targetFormat, videoStream, audioStream)
}

type MediaConverterFacade struct {
	audioExtractor *AudioExtractor
	videoDecoder   *VideoDecoder
	encoder        *MediaEncoder
}

func NewMediaConverterFacade() *MediaConverterFacade {
	return &MediaConverterFacade{
		audioExtractor: &AudioExtractor{},
		videoDecoder:   &VideoDecoder{},
		encoder:        &MediaEncoder{},
	}
}

func (m *MediaConverterFacade) Convert(filename, targetFormat string) string {
	audio := m.audioExtractor.ExtractAudio(filename)
	video := m.videoDecoder.DecodeVideo(filename)
	return m.encoder.Encode(video, audio, targetFormat)
}
