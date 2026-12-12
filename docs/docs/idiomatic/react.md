---
id: react
title: React Design Patterns
sidebar_label: React
description: "Modern UI component patterns in React: Compound Components and Custom Hooks."
---

# React Idiomatic Patterns

React applications model user interfaces as pure functions of state. Rather than relying on inheritance hierarchies or manual DOM event wiring, React provides declarative idioms that separate presentation from state management and component composition.

---

## 1. Compound Components Pattern

### Intent & Problem
Complex UI controls such as Tabs, Accordions, Dialogs, and Select menus require multiple coordinating parts that share state (e.g. which tab is active, whether an accordion section is collapsed). Passing props through intermediary containers ("prop drilling") creates fragile coupling and inflexible layouts.

The **Compound Components Pattern** establishes an implicit contract between a parent component and its child subcomponents using React Context. The parent manages shared state and coordinates subcomponents without requiring explicit callback props passed to every child.

### Implementation

```tsx
import {
  createContext,
  useContext,
  useState,
  useCallback,
  type ReactNode,
  type HTMLAttributes,
} from 'react';

interface TabsContextValue {
  activeTab: string;
  setActiveTab: (value: string) => void;
}

const TabsContext = createContext<TabsContextValue | null>(null);

export function useTabsContext(): TabsContextValue {
  const context = useContext(TabsContext);
  if (!context) {
    throw new Error('Tabs compound subcomponents must be used within a <Tabs> provider');
  }
  return context;
}

export interface TabsProps extends HTMLAttributes<HTMLDivElement> {
  value?: string;
  defaultValue?: string;
  onValueChange?: (value: string) => void;
  children: ReactNode;
}

export function TabsRoot({
  value,
  defaultValue = '',
  onValueChange,
  children,
  className,
  ...rest
}: TabsProps) {
  const [internalValue, setInternalValue] = useState(defaultValue);
  const isControlled = value !== undefined;
  const activeTab = isControlled ? value : internalValue;

  const setActiveTab = useCallback(
    (nextTab: string) => {
      if (!isControlled) {
        setInternalValue(nextTab);
      }
      onValueChange?.(nextTab);
    },
    [isControlled, onValueChange]
  );

  return (
    <TabsContext.Provider value={{ activeTab, setActiveTab }}>
      <div className={className} data-slot="tabs" {...rest}>
        {children}
      </div>
    </TabsContext.Provider>
  );
}

export function TabsTrigger({ value, disabled = false, children, ...rest }: { value: string; disabled?: boolean; children: ReactNode }) {
  const { activeTab, setActiveTab } = useTabsContext();
  const isSelected = activeTab === value;

  return (
    <button
      role="tab"
      aria-selected={isSelected}
      data-state={isSelected ? 'active' : 'inactive'}
      disabled={disabled}
      onClick={() => !disabled && setActiveTab(value)}
      {...rest}
    >
      {children}
    </button>
  );
}

export function TabsPanel({ value, children, ...rest }: { value: string; children: ReactNode }) {
  const { activeTab } = useTabsContext();
  if (activeTab !== value) return null;

  return (
    <div role="tabpanel" data-state="active" {...rest}>
      {children}
    </div>
  );
}

export const Tabs = Object.assign(TabsRoot, {
  Trigger: TabsTrigger,
  Panel: TabsPanel,
});
```

### Declarative Usage

```tsx
<Tabs defaultValue="overview">
  <Tabs.Trigger value="overview">Overview</Tabs.Trigger>
  <Tabs.Trigger value="analytics">Analytics</Tabs.Trigger>

  <Tabs.Panel value="overview">Dashboard summary metrics...</Tabs.Panel>
  <Tabs.Panel value="analytics">Deep-dive graph analytics...</Tabs.Panel>
</Tabs>
```

### Comparison to GoF Patterns
- **GoF Composite**: Compound components form a component tree where child nodes participate in a coordinated structure, but unlike GoF Composite, children do not need to implement a uniform interface with uniform leaf/branch methods.
- **GoF Mediator**: The root `<Tabs>` component acts as an implicit Mediator via Context, decoupling sibling components (`Tabs.Trigger` and `Tabs.Panel`) so they never reference each other directly.

### When to Use & When NOT to Use

#### When to Use
- Multi-part interactive UI controls with shared state (e.g. Tabs, Accordions, Dialogs, Select menus, Steppers).
- Design system libraries where consumers require complete flexibility over layout and placement of subcomponents.

#### When NOT to Use
- Simple atomic components with no shared state or coordination (adds unnecessary Context indirection).

---

## 2. Custom Hooks Pattern

### Intent & Problem
In traditional object-oriented UI frameworks, reusing stateful logic across components required inheritance (base controller classes), Higher-Order Components (HOCs), or Render Props. These approaches introduced "wrapper hell", confusing `this` binding, and artificial hierarchy depth.

A **Custom Hook** is a JavaScript function whose name starts with `use` and that can call other React hooks. It encapsulates stateful behavior and side effects into reusable, composable functions without altering the component hierarchy.

### Implementation

```typescript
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

export function useCounter(
  initialValue: number = 0,
  options: UseCounterOptions = {}
): UseCounterReturn {
  const { min, max, step = 1 } = options;

  const clamp = (val: number) => {
    let res = val;
    if (min !== undefined && res < min) res = min;
    if (max !== undefined && res > max) res = max;
    return res;
  };

  const [count, setCount] = useState<number>(() => clamp(initialValue));

  const increment = useCallback(() => setCount((c) => clamp(c + step)), [min, max, step]);
  const decrement = useCallback(() => setCount((c) => clamp(c - step)), [min, max, step]);
  const reset = useCallback(() => setCount(clamp(initialValue)), [initialValue, min, max]);

  return { count, increment, decrement, reset, set: (v) => setCount((prev) => clamp(typeof v === 'function' ? v(prev) : v)) };
}
```

### Comparison to GoF Patterns
- **GoF Strategy Pattern**: In GoF, behaviors are injected as strategy objects implementing an interface. Custom hooks act as declarative functional strategies: components inject and invoke them to obtain reactive state slices and dispatch functions.
- **GoF Observer Pattern**: Custom hooks replace manual Observer subscriptions. React's reconciliation engine automatically re-renders consumers whenever the hook's underlying state changes, eliminating manual subscription cleanup and memory leaks.

### When to Use & When NOT to Use

#### When to Use
- Reusing stateful logic across multiple independent components (e.g. data fetching, pagination, form validation, event listeners).
- Separating UI rendering concerns ("Pure UI") from reactive business state and side effects.

#### When NOT to Use
- Pure stateless calculations or formatters (prefer standard pure TypeScript functions).
