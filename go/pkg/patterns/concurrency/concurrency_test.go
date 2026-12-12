package concurrency_test

import (
	"sort"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/sylhare/DesignPattern/go/pkg/patterns/concurrency"
)

func TestWorkerPool(t *testing.T) {
	pool := concurrency.NewWorkerPool(3)

	jobs := []concurrency.Job{
		{ID: 1, Input: 10},
		{ID: 2, Input: 20},
		{ID: 3, Input: 30},
		{ID: 4, Input: 40},
	}

	results := pool.Process(jobs, func(j concurrency.Job) concurrency.Result {
		return concurrency.Result{
			JobID:  j.ID,
			Output: j.Input * 2,
		}
	})

	assert.Len(t, results, 4)

	sort.Slice(results, func(i, j int) bool {
		return results[i].JobID < results[j].JobID
	})

	assert.Equal(t, 20, results[0].Output)
	assert.Equal(t, 40, results[1].Output)
	assert.Equal(t, 60, results[2].Output)
	assert.Equal(t, 80, results[3].Output)
}

func TestFanOutFanInPipeline(t *testing.T) {
	nums := []int{1, 2, 3, 4, 5}
	results := concurrency.RunFanOutFanIn(nums, 3, func(n int) int {
		return n * n
	})

	assert.Len(t, results, 5)
	sort.Ints(results)
	assert.Equal(t, []int{1, 4, 9, 16, 25}, results)
}
