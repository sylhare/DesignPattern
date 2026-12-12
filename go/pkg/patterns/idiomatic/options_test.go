package idiomatic_test

import (
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	"github.com/sylhare/DesignPattern/go/pkg/patterns/idiomatic"
)

func TestFunctionalOptions_Defaults(t *testing.T) {
	srv, err := idiomatic.NewServer()
	require.NoError(t, err)
	require.NotNil(t, srv)

	assert.Equal(t, "127.0.0.1", srv.Host())
	assert.Equal(t, 8080, srv.Port())
	assert.Equal(t, 30*time.Second, srv.Timeout())
	assert.Equal(t, 100, srv.MaxConns())
	assert.False(t, srv.TLSEnabled())
	assert.Equal(t, 1000, srv.RateLimit())
	assert.Equal(t, "127.0.0.1:8080", srv.Addr())
}

func TestFunctionalOptions_CustomConfiguration(t *testing.T) {
	srv, err := idiomatic.NewServer(
		idiomatic.WithHost("0.0.0.0"),
		idiomatic.WithPort(9443),
		idiomatic.WithTimeout(15*time.Second),
		idiomatic.WithMaxConnections(500),
		idiomatic.WithTLS(true),
		idiomatic.WithRateLimit(5000),
		nil, // Ensure nil options are safely skipped
	)
	require.NoError(t, err)
	require.NotNil(t, srv)

	assert.Equal(t, "0.0.0.0", srv.Host())
	assert.Equal(t, 9443, srv.Port())
	assert.Equal(t, 15*time.Second, srv.Timeout())
	assert.Equal(t, 500, srv.MaxConns())
	assert.True(t, srv.TLSEnabled())
	assert.Equal(t, 5000, srv.RateLimit())
	assert.Equal(t, "0.0.0.0:9443", srv.Addr())
}

func TestFunctionalOptions_ValidationErrors(t *testing.T) {
	t.Run("empty host", func(t *testing.T) {
		srv, err := idiomatic.NewServer(idiomatic.WithHost("   "))
		assert.Error(t, err)
		assert.Nil(t, srv)
		assert.Contains(t, err.Error(), "host cannot be empty")
	})

	t.Run("invalid port zero", func(t *testing.T) {
		srv, err := idiomatic.NewServer(idiomatic.WithPort(0))
		assert.Error(t, err)
		assert.Nil(t, srv)
		assert.Contains(t, err.Error(), "invalid port")
	})

	t.Run("invalid port negative", func(t *testing.T) {
		srv, err := idiomatic.NewServer(idiomatic.WithPort(-80))
		assert.Error(t, err)
		assert.Nil(t, srv)
	})

	t.Run("invalid port above range", func(t *testing.T) {
		srv, err := idiomatic.NewServer(idiomatic.WithPort(70000))
		assert.Error(t, err)
		assert.Nil(t, srv)
	})

	t.Run("negative timeout", func(t *testing.T) {
		srv, err := idiomatic.NewServer(idiomatic.WithTimeout(-1 * time.Second))
		assert.Error(t, err)
		assert.Nil(t, srv)
		assert.Contains(t, err.Error(), "timeout must be positive")
	})

	t.Run("invalid max conns", func(t *testing.T) {
		srv, err := idiomatic.NewServer(idiomatic.WithMaxConnections(0))
		assert.Error(t, err)
		assert.Nil(t, srv)
		assert.Contains(t, err.Error(), "max connections must be greater than zero")
	})

	t.Run("invalid rate limit", func(t *testing.T) {
		srv, err := idiomatic.NewServer(idiomatic.WithRateLimit(-10))
		assert.Error(t, err)
		assert.Nil(t, srv)
		assert.Contains(t, err.Error(), "rate limit must be greater than zero")
	})
}
