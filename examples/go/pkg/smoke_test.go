package pkg

import (
	"testing"

	"github.com/stretchr/testify/assert"
)

func Greeting() string {
	return "Design Patterns in Go"
}

func TestSmoke(t *testing.T) {
	assert.Equal(t, "Design Patterns in Go", Greeting())
}
