package creational

import (
	"sync"
)

type AppConfig struct {
	mu       sync.RWMutex
	settings map[string]string
}

var (
	configInstance *AppConfig
	configOnce     sync.Once
)

func GetConfigInstance() *AppConfig {
	configOnce.Do(func() {
		configInstance = &AppConfig{
			settings: make(map[string]string),
		}
	})
	return configInstance
}

func ResetConfigInstanceForTest() {
	configInstance = nil
	configOnce = sync.Once{}
}

func (c *AppConfig) Get(key string) (string, bool) {
	c.mu.RLock()
	defer c.mu.RUnlock()
	val, exists := c.settings[key]
	return val, exists
}

func (c *AppConfig) Set(key, value string) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.settings[key] = value
}

func (c *AppConfig) Clear() {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.settings = make(map[string]string)
}
