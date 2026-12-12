package structural_test

import (
	"encoding/base64"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/sylhare/DesignPattern/go/pkg/patterns/structural"
)

func TestAdapterPattern(t *testing.T) {
	legacy := &structural.LegacyStripeService{}
	adapter := structural.NewStripePaymentAdapter(legacy)

	res := adapter.Pay(39.99)
	assert.Equal(t, "Charged 3999 cents via LegacyStripeService", res)
}

func TestDecoratorPattern(t *testing.T) {
	base := &structural.BaseMessageSender{}
	timestamped := structural.NewTimestampDecorator(base)
	encrypted := structural.NewEncryptionDecorator(timestamped)

	assert.Equal(t, "Hello", base.Send("Hello"))
	assert.Equal(t, "[2026-01-01T00:00:00Z] Hello", timestamped.Send("Hello"))

	expectedEnc := base64.StdEncoding.EncodeToString([]byte("[2026-01-01T00:00:00Z] Hello"))
	assert.Equal(t, "ENCRYPTED:"+expectedEnc, encrypted.Send("Hello"))
}

func TestFacadePattern(t *testing.T) {
	facade := structural.NewMediaConverterFacade()
	out := facade.Convert("sample.mp4", "webm")
	assert.Equal(t, "encoded_media[webm](decoded_frames_from_sample.mp4,audio_stream_from_sample.mp4)", out)
}

func TestProxyPattern(t *testing.T) {
	realFetcher := &structural.RealDataFetcher{}
	proxy := structural.NewCachingDataFetcherProxy(realFetcher)

	assert.Equal(t, "result_for_item-1", proxy.FetchData("item-1"))
	assert.Equal(t, 1, realFetcher.CallCount)

	// Second fetch should hit cache
	assert.Equal(t, "result_for_item-1", proxy.FetchData("item-1"))
	assert.Equal(t, 1, realFetcher.CallCount)

	// Different query calls real fetcher
	assert.Equal(t, "result_for_item-2", proxy.FetchData("item-2"))
	assert.Equal(t, 2, realFetcher.CallCount)
	assert.Equal(t, 2, proxy.GetCacheSize())
}
