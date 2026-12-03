#include "vision_guard.h"
#include "fsm.h"
#include <assert.h>
#include <stdio.h>
static void inspection(void)
{
    const fsm_config_t config = {100, 200, 300, 20};
    sorter_fsm_t f;
    for (int accepted = 0; accepted < 2; ++accepted) {
        assert(fsm_init(&f, &config, 0));
        assert(fsm_event(&f, EV_INSPECT, 1) == ACT_CAPTURE);
        assert(f.state == SORT_INSPECT_CAPTURE && !f.armed && !f.referenced);
        assert(fsm_event(&f, EV_ARM, 2) == ACT_NONE);
        assert(fsm_event(&f, EV_HOME, 2) == ACT_NONE);
        assert(fsm_event(&f, EV_TRIGGER, 2) == ACT_NONE);
        assert(fsm_event(&f, EV_INSPECT, 2) == ACT_NONE);
        assert(fsm_event(&f, EV_ACCEPT, 2) == ACT_NONE);
        assert(fsm_event(&f, EV_CAPTURED, 3) == ACT_NONE);
        assert(f.state == SORT_INSPECT_INFERENCE);
        assert(fsm_event(&f, accepted ? EV_ACCEPT : EV_REJECT, 4) == ACT_NONE);
        assert(f.state == SORT_UNHOMED && !f.armed && !f.referenced);
        assert(fsm_event(&f, EV_ACCEPT, 5) == ACT_NONE);
        assert(fsm_event(&f, EV_HOME, 5) == ACT_NONE);
    }
    const sort_state_t states[] = {SORT_INSPECT_CAPTURE, SORT_INSPECT_INFERENCE};
    const unsigned deadlines[] = {100, 200};
    for (unsigned i = 0; i < 2; ++i) {
        for (int e = EV_ARM; e <= EV_INSPECT; ++e) {
            assert(fsm_init(&f, &config, UINT32_MAX - 20));
            f.state = states[i];
            unsigned action = fsm_event(&f, (sort_event_t)e, f.entered_ms + 1);
            assert(!(action & (ACT_ARM | ACT_REFERENCE | ACT_CAPTURE | ACT_SORT | ACT_RETURN)));
            assert(!f.armed && !f.referenced);
        }
        assert(fsm_init(&f, &config, UINT32_MAX - 20)); f.state = states[i];
        assert(fsm_event(&f, EV_TICK, f.entered_ms + deadlines[i] - 1) == ACT_NONE);
        assert(fsm_event(&f, EV_TICK, f.entered_ms + deadlines[i]) == ACT_DISABLE);
        assert(f.fault == (i ? FAULT_INFERENCE : FAULT_CAPTURE));
        bool busy = true;
        assert(!vision_event_current(1, 2, 1, true, &busy) && !busy);
        assert(fsm_event(&f, EV_ACCEPT, 400) == ACT_NONE && f.state == SORT_FAULT);
        assert(fsm_event(&f, EV_RECOVER, 401) == ACT_NONE && f.state == SORT_UNHOMED);
    }
    assert(fsm_init(&f, &config, 0));
    assert(fsm_event(&f, EV_ARM, 0) == ACT_ARM);
    assert(fsm_event(&f, EV_INSPECT, 1) == ACT_NONE && f.state == SORT_UNHOMED);
    assert(fsm_event(&f, EV_HOME, 2) == ACT_REFERENCE);
    assert(fsm_event(&f, EV_INSPECT, 3) == ACT_NONE && f.state == SORT_IDLE);
    puts("PASS inspection FSM: disarmed capture, no motor actions, all events, timeout rollover and stale results");
}
int main(void)
{
    inspection();
    const fsm_config_t config = {100, 100, 100, 20};
    sorter_fsm_t f;
    for (int cancel = 0; cancel < 2; ++cancel) {
        assert(fsm_init(&f, &config, 0));
        fsm_event(&f, EV_ARM, 0); fsm_event(&f, EV_HOME, 0);
        fsm_event(&f, EV_TRIGGER, 1);
        bool busy = true;
        assert(vision_event_current(1, 1, 1, false, &busy) && busy);
        fsm_event(&f, EV_CAPTURED, 2);
        assert(fsm_event(&f, cancel ? EV_STOP : EV_TICK, 102) == ACT_DISABLE);
        assert(!vision_event_current(1, 2, 1, false, &busy) && busy);
        assert(!vision_event_current(1, 2, 1, true, &busy) && !busy);
        assert(f.state == SORT_FAULT);
        fsm_event(&f, EV_RECOVER, 103);
        assert(!vision_event_current(1, 2, 1, true, &busy));
        assert(f.state == SORT_UNHOMED && !f.armed);
        fsm_event(&f, EV_ARM, 104); fsm_event(&f, EV_HOME, 104);
        fsm_event(&f, EV_TRIGGER, 105); busy = true;
        assert(!vision_event_current(1, 3, 3, true, &busy) && busy);
        assert(vision_event_current(3, 3, 3, false, &busy));
        fsm_event(&f, EV_CAPTURED, 106);
        assert(vision_event_current(3, 3, 3, true, &busy) && !busy);
        assert(fsm_event(&f, EV_REJECT, 107) == ACT_NONE && f.state == SORT_IDLE);
    }
    puts("PASS vision lifecycle: cancellation, timeout, recovery, stale/duplicate completion, new request isolation");
}
