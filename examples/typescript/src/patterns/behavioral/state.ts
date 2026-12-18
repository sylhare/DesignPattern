export interface StateContext {
  setState(state: TrafficLightState): void;
}

export interface TrafficLightState {
  name: string;
  next(context: StateContext): string;
}

export class RedState implements TrafficLightState {
  public readonly name = 'RED';

  next(context: StateContext): string {
    context.setState(new GreenState());
    return 'Changed from RED to GREEN';
  }
}

export class GreenState implements TrafficLightState {
  public readonly name = 'GREEN';

  next(context: StateContext): string {
    context.setState(new YellowState());
    return 'Changed from GREEN to YELLOW';
  }
}

export class YellowState implements TrafficLightState {
  public readonly name = 'YELLOW';

  next(context: StateContext): string {
    context.setState(new RedState());
    return 'Changed from YELLOW to RED';
  }
}

export class TrafficLight implements StateContext {
  private currentState: TrafficLightState;

  constructor(initialState?: TrafficLightState) {
    this.currentState = initialState ?? new RedState();
  }

  setState(state: TrafficLightState): void {
    this.currentState = state;
  }

  getState(): TrafficLightState {
    return this.currentState;
  }

  change(): string {
    return this.currentState.next(this);
  }
}
