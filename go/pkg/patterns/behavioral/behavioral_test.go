package behavioral_test

import (
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/sylhare/DesignPattern/go/pkg/patterns/behavioral"
)

func TestStrategyPattern(t *testing.T) {
	standard := &behavioral.StandardShippingStrategy{}
	express := &behavioral.ExpressShippingStrategy{}
	overnight := &behavioral.OvernightShippingStrategy{}

	calculator := behavioral.NewShippingCostCalculator(standard)
	assert.Equal(t, 15.0, calculator.CalculateCost(10.0))

	calculator.SetStrategy(express)
	assert.Equal(t, 30.0, calculator.CalculateCost(10.0))

	calculator.SetStrategy(overnight)
	assert.Equal(t, 75.0, calculator.CalculateCost(10.0))
}

type MockObserver struct {
	events []string
}

func (m *MockObserver) Update(data string) {
	m.events = append(m.events, data)
}

func TestObserverPattern(t *testing.T) {
	observable := behavioral.NewObservable()
	obs1 := &MockObserver{}
	obs2 := &MockObserver{}

	observable.Subscribe(obs1)
	observable.Subscribe(obs2)
	assert.Equal(t, 2, observable.ObserverCount())

	observable.Notify("event-1")
	assert.Equal(t, []string{"event-1"}, obs1.events)
	assert.Equal(t, []string{"event-1"}, obs2.events)

	observable.Unsubscribe(obs1)
	assert.Equal(t, 1, observable.ObserverCount())

	observable.Notify("event-2")
	assert.Equal(t, []string{"event-1"}, obs1.events)
	assert.Equal(t, []string{"event-1", "event-2"}, obs2.events)
}

func TestCommandPattern(t *testing.T) {
	doc := behavioral.NewTextDocument()
	history := behavioral.NewCommandHistory()

	cmd1 := behavioral.NewAppendTextCommand(doc, "Hello")
	cmd2 := behavioral.NewAppendTextCommand(doc, " World")

	history.ExecuteCommand(cmd1)
	assert.Equal(t, "Hello", doc.GetText())

	history.ExecuteCommand(cmd2)
	assert.Equal(t, "Hello World", doc.GetText())
	assert.Equal(t, 2, history.HistoryLength())

	assert.True(t, history.Undo())
	assert.Equal(t, "Hello", doc.GetText())

	assert.True(t, history.Undo())
	assert.Equal(t, "", doc.GetText())

	assert.False(t, history.Undo())
}

func TestChainOfResponsibilityPattern(t *testing.T) {
	auth := &behavioral.AuthenticationHandler{}
	rateLimit := behavioral.NewRateLimitHandler(5)
	validator := &behavioral.PayloadValidationHandler{}

	auth.SetNext(rateLimit)
	rateLimit.SetNext(validator)

	// Unauthorized
	req1 := &behavioral.HTTPRequestContext{RequestCount: 1, Body: "ok"}
	assert.Equal(t, "FAIL: Unauthorized", auth.Handle(req1))

	// Rate limit exceeded
	req2 := &behavioral.HTTPRequestContext{Token: "valid-token", RequestCount: 6, Body: "ok"}
	assert.Equal(t, "FAIL: Rate limit exceeded", auth.Handle(req2))

	// Missing body
	req3 := &behavioral.HTTPRequestContext{Token: "valid-token", RequestCount: 2, Body: ""}
	assert.Equal(t, "FAIL: Missing body", auth.Handle(req3))

	// Success
	req4 := &behavioral.HTTPRequestContext{Token: "valid-token", RequestCount: 2, Body: "valid payload"}
	assert.Equal(t, "OK: Request processed successfully", auth.Handle(req4))
}
