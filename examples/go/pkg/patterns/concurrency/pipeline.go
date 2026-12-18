package concurrency

import (
	"sync"
)

// Generate sends integers to an output channel and closes it when done.
func Generate(nums ...int) <-chan int {
	out := make(chan int, len(nums))
	go func() {
		defer close(out)
		for _, n := range nums {
			out <- n
		}
	}()
	return out
}

// FanOut distributes items from the input channel across multiple worker channels.
func FanOut(in <-chan int, workers int, fn func(int) int) []<-chan int {
	if workers <= 0 {
		workers = 1
	}

	channels := make([]<-chan int, workers)
	for i := 0; i < workers; i++ {
		out := make(chan int)
		channels[i] = out
		go func(ch chan int) {
			defer close(ch)
			for n := range in {
				ch <- fn(n)
			}
		}(out)
	}

	return channels
}

// FanIn consolidates multiple input channels into a single output channel.
func FanIn(channels ...<-chan int) <-chan int {
	out := make(chan int)
	var wg sync.WaitGroup

	for _, ch := range channels {
		wg.Add(1)
		go func(c <-chan int) {
			defer wg.Done()
			for val := range c {
				out <- val
			}
		}(ch)
	}

	go func() {
		wg.Wait()
		close(out)
	}()

	return out
}

// RunFanOutFanIn executes the entire pipeline end-to-end.
func RunFanOutFanIn(nums []int, workers int, fn func(int) int) []int {
	in := Generate(nums...)
	workerChs := FanOut(in, workers, fn)
	merged := FanIn(workerChs...)

	var results []int
	for val := range merged {
		results = append(results, val)
	}
	return results
}
