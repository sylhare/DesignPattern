package behavioral

import "sync"

type Observer interface {
	Update(data string)
}

type Observable struct {
	mu        sync.RWMutex
	observers map[Observer]struct{}
}

func NewObservable() *Observable {
	return &Observable{
		observers: make(map[Observer]struct{}),
	}
}

func (o *Observable) Subscribe(observer Observer) {
	o.mu.Lock()
	defer o.mu.Unlock()
	o.observers[observer] = struct{}{}
}

func (o *Observable) Unsubscribe(observer Observer) {
	o.mu.Lock()
	defer o.mu.Unlock()
	delete(o.observers, observer)
}

func (o *Observable) Notify(data string) {
	o.mu.RLock()
	defer o.mu.RUnlock()
	for obs := range o.observers {
		obs.Update(data)
	}
}

func (o *Observable) ObserverCount() int {
	o.mu.RLock()
	defer o.mu.RUnlock()
	return len(o.observers)
}
