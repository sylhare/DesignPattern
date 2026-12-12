package creational_test

import (
	"sync"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	"github.com/sylhare/DesignPattern/go/pkg/patterns/creational"
)

func TestFactoryPattern(t *testing.T) {
	email, err := creational.CreateNotification("email")
	require.NoError(t, err)
	assert.Equal(t, "[Email] Sent: Hello", email.Send("Hello"))

	sms, err := creational.CreateNotification("sms")
	require.NoError(t, err)
	assert.Equal(t, "[SMS] Sent: Alert", sms.Send("Alert"))

	push, err := creational.CreateNotification("push")
	require.NoError(t, err)
	assert.Equal(t, "[Push] Sent: Ping", push.Send("Ping"))

	unknown, err := creational.CreateNotification("telepathy")
	assert.Error(t, err)
	assert.Nil(t, unknown)
}

func TestBuilderPattern(t *testing.T) {
	builder := creational.NewHTTPRequestBuilder().
		SetURL("https://api.example.com/v1").
		SetMethod("post").
		AddHeader("Authorization", "Bearer 123").
		SetBody(`{"user":"john"}`).
		SetTimeout(10 * time.Second)

	req, err := builder.Build()
	require.NoError(t, err)
	assert.Equal(t, "https://api.example.com/v1", req.URL)
	assert.Equal(t, "POST", req.Method)
	assert.Equal(t, "Bearer 123", req.Headers["Authorization"])
	assert.Equal(t, `{"user":"john"}`, req.Body)
	assert.Equal(t, 10*time.Second, req.Timeout)

	emptyReq, err := creational.NewHTTPRequestBuilder().Build()
	assert.Error(t, err)
	assert.Nil(t, emptyReq)
}

func TestSingletonPattern(t *testing.T) {
	creational.ResetConfigInstanceForTest()

	var wg sync.WaitGroup
	instances := make([]*creational.AppConfig, 10)

	for i := 0; i < 10; i++ {
		wg.Add(1)
		go func(idx int) {
			defer wg.Done()
			instances[idx] = creational.GetConfigInstance()
		}(i)
	}
	wg.Wait()

	first := instances[0]
	for i := 1; i < 10; i++ {
		assert.Same(t, first, instances[i])
	}

	first.Set("environment", "production")
	val, exists := instances[5].Get("environment")
	assert.True(t, exists)
	assert.Equal(t, "production", val)

	first.Clear()
	_, exists = instances[9].Get("environment")
	assert.False(t, exists)
}
