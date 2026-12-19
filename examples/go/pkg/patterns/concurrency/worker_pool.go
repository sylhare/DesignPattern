package concurrency

import (
	"sync"
)

type Job struct {
	ID    int
	Input int
}

type Result struct {
	JobID  int
	Output int
}

type WorkerPool struct {
	numWorkers int
}

func NewWorkerPool(numWorkers int) *WorkerPool {
	if numWorkers <= 0 {
		numWorkers = 1
	}
	return &WorkerPool{numWorkers: numWorkers}
}

func (wp *WorkerPool) Process(jobs []Job, processFn func(Job) Result) []Result {
	jobsCh := make(chan Job, len(jobs))
	resultsCh := make(chan Result, len(jobs))

	var wg sync.WaitGroup

	for i := 0; i < wp.numWorkers; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for job := range jobsCh {
				resultsCh <- processFn(job)
			}
		}()
	}

	for _, job := range jobs {
		jobsCh <- job
	}
	close(jobsCh)

	wg.Wait()
	close(resultsCh)

	results := make([]Result, 0, len(jobs))
	for res := range resultsCh {
		results = append(results, res)
	}

	return results
}
