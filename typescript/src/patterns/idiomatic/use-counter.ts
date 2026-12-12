import { useState, useCallback } from 'react';

export interface UseCounterOptions {
  min?: number;
  max?: number;
  step?: number;
}

export interface UseCounterReturn {
  count: number;
  increment: () => void;
  decrement: () => void;
  reset: () => void;
  set: (value: number | ((prev: number) => number)) => void;
}

export function clampValue(val: number, min?: number, max?: number): number {
  let clamped = val;
  if (min !== undefined && clamped < min) {
    clamped = min;
  }
  if (max !== undefined && clamped > max) {
    clamped = max;
  }
  return clamped;
}

export function useCounter(
  initialValue: number = 0,
  options: UseCounterOptions = {}
): UseCounterReturn {
  const { min, max, step = 1 } = options;

  const [count, setCountState] = useState<number>(() =>
    clampValue(initialValue, min, max)
  );

  const increment = useCallback(() => {
    setCountState((prev) => clampValue(prev + step, min, max));
  }, [min, max, step]);

  const decrement = useCallback(() => {
    setCountState((prev) => clampValue(prev - step, min, max));
  }, [min, max, step]);

  const reset = useCallback(() => {
    setCountState(clampValue(initialValue, min, max));
  }, [initialValue, min, max]);

  const set = useCallback(
    (value: number | ((prev: number) => number)) => {
      setCountState((prev) => {
        const next = typeof value === 'function' ? value(prev) : value;
        return clampValue(next, min, max);
      });
    },
    [min, max]
  );

  return {
    count,
    increment,
    decrement,
    reset,
    set,
  };
}
