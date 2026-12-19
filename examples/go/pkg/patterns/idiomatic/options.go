package idiomatic

import (
	"errors"
	"fmt"
	"strings"
	"time"
)

// Server represents a configured server instance using the Functional Options pattern.
type Server struct {
	host       string
	port       int
	timeout    time.Duration
	maxConns   int
	tlsEnabled bool
	rateLimit  int
}

// Option is a functional option for configuring a Server.
type Option func(*Server) error

// WithHost configures the server binding host.
func WithHost(host string) Option {
	return func(s *Server) error {
		host = strings.TrimSpace(host)
		if host == "" {
			return errors.New("server host cannot be empty")
		}
		s.host = host
		return nil
	}
}

// WithPort configures the server listening port.
func WithPort(port int) Option {
	return func(s *Server) error {
		if port < 1 || port > 65535 {
			return fmt.Errorf("invalid port %d: must be between 1 and 65535", port)
		}
		s.port = port
		return nil
	}
}

// WithTimeout configures the server request timeout.
func WithTimeout(timeout time.Duration) Option {
	return func(s *Server) error {
		if timeout <= 0 {
			return errors.New("server timeout must be positive")
		}
		s.timeout = timeout
		return nil
	}
}

// WithMaxConnections configures the maximum concurrent connections allowed.
func WithMaxConnections(maxConns int) Option {
	return func(s *Server) error {
		if maxConns <= 0 {
			return errors.New("max connections must be greater than zero")
		}
		s.maxConns = maxConns
		return nil
	}
}

// WithTLS enables or disables TLS encryption.
func WithTLS(enabled bool) Option {
	return func(s *Server) error {
		s.tlsEnabled = enabled
		return nil
	}
}

// WithRateLimit configures maximum requests allowed per second.
func WithRateLimit(rps int) Option {
	return func(s *Server) error {
		if rps <= 0 {
			return errors.New("rate limit must be greater than zero")
		}
		s.rateLimit = rps
		return nil
	}
}

// NewServer creates a Server instance applying defaults and provided functional options.
func NewServer(opts ...Option) (*Server, error) {
	// Sensible defaults
	srv := &Server{
		host:       "127.0.0.1",
		port:       8080,
		timeout:    30 * time.Second,
		maxConns:   100,
		tlsEnabled: false,
		rateLimit:  1000,
	}

	for _, opt := range opts {
		if opt == nil {
			continue
		}
		if err := opt(srv); err != nil {
			return nil, fmt.Errorf("failed to apply server option: %w", err)
		}
	}

	return srv, nil
}

// Host returns the configured host.
func (s *Server) Host() string {
	return s.host
}

// Port returns the configured port.
func (s *Server) Port() int {
	return s.port
}

// Timeout returns the request timeout.
func (s *Server) Timeout() time.Duration {
	return s.timeout
}

// MaxConns returns maximum concurrent connections.
func (s *Server) MaxConns() int {
	return s.maxConns
}

// TLSEnabled reports whether TLS is enabled.
func (s *Server) TLSEnabled() bool {
	return s.tlsEnabled
}

// RateLimit returns the requests-per-second limit.
func (s *Server) RateLimit() int {
	return s.rateLimit
}

// Addr returns the network address string.
func (s *Server) Addr() string {
	return fmt.Sprintf("%s:%d", s.host, s.port)
}
