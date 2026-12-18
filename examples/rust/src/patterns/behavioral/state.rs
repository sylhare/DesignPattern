pub trait TrafficLightState: Send + Sync {
    fn next_state(&self) -> Box<dyn TrafficLightState>;
    fn name(&self) -> &'static str;
}

pub struct RedLight;
impl TrafficLightState for RedLight {
    fn next_state(&self) -> Box<dyn TrafficLightState> {
        Box::new(GreenLight)
    }

    fn name(&self) -> &'static str {
        "RED"
    }
}

pub struct GreenLight;
impl TrafficLightState for GreenLight {
    fn next_state(&self) -> Box<dyn TrafficLightState> {
        Box::new(YellowLight)
    }

    fn name(&self) -> &'static str {
        "GREEN"
    }
}

pub struct YellowLight;
impl TrafficLightState for YellowLight {
    fn next_state(&self) -> Box<dyn TrafficLightState> {
        Box::new(RedLight)
    }

    fn name(&self) -> &'static str {
        "YELLOW"
    }
}

pub struct TrafficLight {
    state: Box<dyn TrafficLightState>,
}

impl Default for TrafficLight {
    fn default() -> Self {
        Self::new()
    }
}

impl TrafficLight {
    pub fn new() -> Self {
        Self {
            state: Box::new(RedLight),
        }
    }

    pub fn change(&mut self) -> &'static str {
        let next = self.state.next_state();
        let name = next.name();
        self.state = next;
        name
    }

    pub fn name(&self) -> &'static str {
        self.state.name()
    }
}
