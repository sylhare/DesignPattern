package creational

import (
	"errors"
	"strings"
	"time"
)

type HTTPRequest struct {
	URL     string
	Method  string
	Headers map[string]string
	Body    string
	Timeout time.Duration
}

type HTTPRequestBuilder struct {
	url     string
	method  string
	headers map[string]string
	body    string
	timeout time.Duration
}

func NewHTTPRequestBuilder() *HTTPRequestBuilder {
	return &HTTPRequestBuilder{
		method:  "GET",
		headers: make(map[string]string),
		timeout: 5 * time.Second,
	}
}

func (b *HTTPRequestBuilder) SetURL(url string) *HTTPRequestBuilder {
	b.url = url
	return b
}

func (b *HTTPRequestBuilder) SetMethod(method string) *HTTPRequestBuilder {
	b.method = strings.ToUpper(method)
	return b
}

func (b *HTTPRequestBuilder) AddHeader(key, value string) *HTTPRequestBuilder {
	b.headers[key] = value
	return b
}

func (b *HTTPRequestBuilder) SetBody(body string) *HTTPRequestBuilder {
	b.body = body
	return b
}

func (b *HTTPRequestBuilder) SetTimeout(timeout time.Duration) *HTTPRequestBuilder {
	b.timeout = timeout
	return b
}

func (b *HTTPRequestBuilder) Build() (*HTTPRequest, error) {
	if strings.TrimSpace(b.url) == "" {
		return nil, errors.New("url is required to build HTTPRequest")
	}

	headersCopy := make(map[string]string, len(b.headers))
	for k, v := range b.headers {
		headersCopy[k] = v
	}

	return &HTTPRequest{
		URL:     b.url,
		Method:  b.method,
		Headers: headersCopy,
		Body:    b.body,
		Timeout: b.timeout,
	}, nil
}
