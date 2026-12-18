package behavioral

import "strings"

type HTTPRequestContext struct {
	Token        string
	RequestCount int
	Body         string
}

type RequestHandler interface {
	SetNext(handler RequestHandler) RequestHandler
	Handle(req *HTTPRequestContext) string
}

type BaseRequestHandler struct {
	next RequestHandler
}

func (b *BaseRequestHandler) SetNext(handler RequestHandler) RequestHandler {
	b.next = handler
	return handler
}

func (b *BaseRequestHandler) Handle(req *HTTPRequestContext) string {
	if b.next != nil {
		return b.next.Handle(req)
	}
	return "OK: Request processed successfully"
}

type AuthenticationHandler struct {
	BaseRequestHandler
}

func (a *AuthenticationHandler) Handle(req *HTTPRequestContext) string {
	if req.Token != "valid-token" {
		return "FAIL: Unauthorized"
	}
	return a.BaseRequestHandler.Handle(req)
}

type RateLimitHandler struct {
	BaseRequestHandler
	maxRequests int
}

func NewRateLimitHandler(maxRequests int) *RateLimitHandler {
	return &RateLimitHandler{
		maxRequests: maxRequests,
	}
}

func (r *RateLimitHandler) Handle(req *HTTPRequestContext) string {
	if req.RequestCount > r.maxRequests {
		return "FAIL: Rate limit exceeded"
	}
	return r.BaseRequestHandler.Handle(req)
}

type PayloadValidationHandler struct {
	BaseRequestHandler
}

func (p *PayloadValidationHandler) Handle(req *HTTPRequestContext) string {
	if strings.TrimSpace(req.Body) == "" {
		return "FAIL: Missing body"
	}
	return p.BaseRequestHandler.Handle(req)
}
