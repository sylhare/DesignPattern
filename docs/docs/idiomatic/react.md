---
id: react
title: React Design Patterns
sidebar_label: React
description: "Modern UI component patterns in React: Compound Components and Custom Hooks."
---

# React Idiomatic Patterns

React applications model user interfaces as pure functions of state.
Rather than relying on inheritance hierarchies or manual DOM event wiring,
React provides declarative idioms that separate presentation from state management and component composition.


## 1. Compound Components Pattern

### Intent & Problem
Complex UI controls such as Tabs, Accordions, Dialogs,
and Select menus require multiple coordinating parts that share state (e.g. which tab is active,
whether an accordion section is collapsed).
Passing props through intermediary containers ("prop drilling") creates fragile coupling and inflexible layouts.

The **Compound Components Pattern** establishes an implicit contract between a parent component and its child
subcomponents using React Context.
The parent manages shared state and coordinates subcomponents without requiring explicit callback props passed to every
child.

### Implementation

> Source: [`examples/typescript/src/patterns/idiomatic/compound-components.tsx`][1]

```tsx
interface TabsContextValue {
  activeTab: string;
  setActiveTab: (value: string) => void;
}

const TabsContext = createContext<TabsContextValue | null>(null);

function useTabsContext(): TabsContextValue {
  const ctx = useContext(TabsContext);
  if (!ctx) throw new Error('Tabs subcomponents must be used within <Tabs>');
  return ctx;
}

function TabsRoot({ defaultValue = '', children }: { defaultValue?: string; children: ReactNode }) {
  const [activeTab, setActiveTab] = useState(defaultValue);
  // ... supports controlled `value` and `onValueChange` in source
  return (
    <TabsContext.Provider value={{ activeTab, setActiveTab }}>
      <div data-slot="tabs">{children}</div>
    </TabsContext.Provider>
  );
}

function TabsTrigger({ value, children }: { value: string; children: ReactNode }) {
  const { activeTab, setActiveTab } = useTabsContext();
  return <button role="tab" aria-selected={activeTab === value} onClick={() => setActiveTab(value)}>{children}</button>;
}

function TabsPanel({ value, children }: { value: string; children: ReactNode }) {
  const { activeTab } = useTabsContext();
  return activeTab === value ? <div role="tabpanel">{children}</div> : null;
}

export const Tabs = Object.assign(TabsRoot, { Trigger: TabsTrigger, Panel: TabsPanel });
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
- Design system libraries where consumers need flexibility over layout and placement of subcomponents.

#### When NOT to Use
- Simple atomic components with no shared state or coordination (adds unnecessary Context indirection).


## 2. Custom Hooks Pattern

### Intent & Problem
In traditional object-oriented UI frameworks,
reusing stateful logic across components required inheritance (base controller classes), Higher-Order Components (HOCs),
or Render Props. These approaches introduced "wrapper hell", confusing `this` binding, and artificial hierarchy depth.

A **Custom Hook** is a JavaScript function whose name starts with `use` and that can call other React hooks.
It encapsulates stateful behavior and side effects into reusable,
composable functions without altering the component hierarchy.

### Implementation

> Source: [`examples/typescript/src/patterns/idiomatic/use-counter.ts`][2]

```typescript
import { useState, useCallback } from 'react';

export interface UseCounterOptions {
  min?: number;
  max?: number;
  step?: number;
}

export function useCounter(initialValue = 0, options: UseCounterOptions = {}) {
  const { min, max, step = 1 } = options;
  const clamp = (v: number) =>
    Math.min(max ?? Infinity, Math.max(min ?? -Infinity, v));

  const [count, setCount] = useState(() => clamp(initialValue));

  const increment = useCallback(() => setCount((c) => clamp(c + step)), [min, max, step]);
  const decrement = useCallback(() => setCount((c) => clamp(c - step)), [min, max, step]);
  const reset = useCallback(() => setCount(clamp(initialValue)), [initialValue, min, max]);
  // ... `set` helper for direct updates in source

  return { count, increment, decrement, reset };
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


## Further Reading & References

- **React Docs**: [Passing Data Deeply with Context][3].
- **React Docs**: [Reusing Logic with Custom Hooks][4].
- **Patterns.dev**: [Compound Pattern][5].

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/idiomatic/compound-components.tsx
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/idiomatic/use-counter.ts
[3]: https://react.dev/learn/passing-data-deeply-with-context
[4]: https://react.dev/learn/reusing-logic-with-custom-hooks
[5]: https://www.patterns.dev/react/compound-pattern/
