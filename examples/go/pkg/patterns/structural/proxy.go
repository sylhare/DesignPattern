package structural

import (
	"fmt"
	"sync"
)

type DataFetcher interface {
	FetchData(query string) string
}

type RealDataFetcher struct {
	mu        sync.Mutex
	CallCount int
}

func (r *RealDataFetcher) FetchData(query string) string {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.CallCount++
	return fmt.Sprintf("result_for_%s", query)
}

type CachingDataFetcherProxy struct {
	realFetcher *RealDataFetcher
	mu          sync.RWMutex
	cache       map[string]string
}

func NewCachingDataFetcherProxy(realFetcher *RealDataFetcher) *CachingDataFetcherProxy {
	return &CachingDataFetcherProxy{
		realFetcher: realFetcher,
		cache:       make(map[string]string),
	}
}

func (c *CachingDataFetcherProxy) FetchData(query string) string {
	c.mu.RLock()
	val, exists := c.cache[query]
	c.mu.RUnlock()
	if exists {
		return val
	}

	result := c.realFetcher.FetchData(query)

	c.mu.Lock()
	c.cache[query] = result
	c.mu.Unlock()

	return result
}

func (c *CachingDataFetcherProxy) GetCacheSize() int {
	c.mu.RLock()
	defer c.mu.RUnlock()
	return len(c.cache)
}

func (c *CachingDataFetcherProxy) ClearCache() {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.cache = make(map[string]string)
}
