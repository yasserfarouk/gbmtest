
## Missing agents:
Year 2017: ShahAgent, taxibox, SimpleAgent all did not work for any protocol and were removed everywhere.

## Strategy Type meaning:

### agents
- TAU Native  The strategy is TAU-native
- AOP Native  The strategy is AOP-native

### data
- TAU Native  The negotiation is between two TAU-native strategies
- AOP Native  The negotiation is between two adapted strategies
- AOP-TAU     The negotiation is between one adapted strategy and one native strategy

## Session Type meaning:

### agents
- TAU (CAB)     TAU negotiation using CAB for both negotiators
- TAU (WAR)     TAU negotiation using CAB for both negotiators
- TAU (Pure)    TAU negotiation between two agents of the same TAU native strategy (CAB-CAB or WAR-WAR).
- TAU (Native)  The strategy is TAU-native
- TAU (Adapted) The strategy is adapted from AOP
- TAU (Mixed)   TAU negotiation between one adapted strategy and one native strategy
- AOP (no)      AOP negotiation with round limit
- AOP (3min)    AOP negotiation with time limit

### data
- TAU (CAB)     TAU negotiation using CAB for both negotiators
- TAU (WAR)     TAU negotiation using CAB for both negotiators
- TAU (Pure)    TAU negotiation between two agents of the same TAU native strategy (CAB-CAB or WAR-WAR).
- TAU (Native)  TAU negotiation between two TAU-native strategies
- TAU (Adapted) TAU negotiation between two AOP-adapted strategies
- TAU (Mixed)   TAU negotiation between one adapted strategy and one native strategy
- AOP (no)      AOP negotiation with round limit
- AOP (3min)    AOP negotiation with time limit
