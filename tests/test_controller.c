#define CONFIG_SORTER_POSITION_LIMIT 200
#define CONFIG_SORTER_START_PERIOD_US 10000
#define CONFIG_SORTER_CRUISE_PERIOD_US 4000
#define CONFIG_SORTER_RAMP_STEPS 20
#define CONFIG_SORTER_STEP_1 14
#define CONFIG_SORTER_STEP_2 2
#define CONFIG_SORTER_DIR_1 13
#define CONFIG_SORTER_DIR_2 12
#define CONFIG_SORTER_ENABLE 15
#define CONFIG_SORTER_RECYCLABLE_1 80
#define CONFIG_SORTER_RECYCLABLE_2 40
#define CONFIG_SORTER_ORGANIC_1 -80
#define CONFIG_SORTER_ORGANIC_2 40
#define CONFIG_SORTER_HAZARDOUS_1 0
#define CONFIG_SORTER_HAZARDOUS_2 -40
#define CONFIG_SORTER_CAPTURE_TIMEOUT_MS 10000
#define CONFIG_SORTER_INFERENCE_TIMEOUT_MS 30000
#define CONFIG_SORTER_MOTION_TIMEOUT_MS 15000
#define CONFIG_SORTER_SETTLE_MS 500
#define CONFIG_SORTER_CONFIDENCE_PERCENT 80
#define CONFIG_SORTER_CLASSIFICATION_MARGIN_PERCENT 10
#define CONFIG_SORTER_MOTION_CALIBRATED 1
#define CONFIG_SORTER_ALLOW_MOCK_MOTION 1
#include "../main/controller.c"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct { unsigned capacity, count; size_t size; unsigned char *data; } fake_queue_t;
static uint32_t clock_ms, notification;
static unsigned arms, references, moves, stops;
static bool camera_ready = true, busy_motor;
static int mutex, task_handle;

QueueHandle_t xQueueCreate(unsigned capacity, size_t item_size)
{
    fake_queue_t *q = calloc(1, sizeof(*q)); assert(q);
    q->capacity = capacity; q->size = item_size;
    q->data = calloc(capacity, item_size); assert(q->data); return q;
}
int xQueueSend(QueueHandle_t queue, const void *item, unsigned ticks)
{
    (void)ticks; fake_queue_t *q = queue;
    if (q->count == q->capacity) return 0;
    memcpy(q->data + q->count++ * q->size, item, q->size); return pdTRUE;
}
int xQueueReceive(QueueHandle_t queue, void *item, unsigned ticks)
{
    (void)ticks; fake_queue_t *q = queue;
    if (!q->count) return 0;
    memcpy(item, q->data, q->size);
    memmove(q->data, q->data + q->size, --q->count * q->size); return pdTRUE;
}
int xQueueReset(QueueHandle_t queue) { ((fake_queue_t *)queue)->count = 0; return pdTRUE; }
SemaphoreHandle_t xSemaphoreCreateMutex(void) { return &mutex; }
int xSemaphoreTake(SemaphoreHandle_t s, unsigned ticks) { (void)ticks; assert(s == &mutex); return pdTRUE; }
int xSemaphoreGive(SemaphoreHandle_t s) { assert(s == &mutex); return pdTRUE; }
int xTaskCreate(void (*task)(void *), const char *name, unsigned stack, void *arg, unsigned priority, TaskHandle_t *handle)
{ (void)task; (void)name; (void)stack; (void)arg; (void)priority; *handle = &task_handle; return pdPASS; }
int xTaskNotify(TaskHandle_t handle, uint32_t value, int action)
{ (void)handle; (void)action; notification |= value; return pdPASS; }
int xTaskNotifyWait(uint32_t entry, uint32_t exit, uint32_t *value, unsigned ticks)
{ (void)entry; (void)exit; (void)ticks; *value = notification; notification = 0; return *value ? pdTRUE : 0; }
unsigned uxTaskGetStackHighWaterMark(TaskHandle_t handle) { (void)handle; return 4096; }
void vTaskDelay(unsigned ticks) { clock_ms += ticks; }
int64_t esp_timer_get_time(void) { return (int64_t)clock_ms * 1000; }
void *heap_caps_malloc(size_t n, unsigned caps) { (void)caps; return malloc(n); }
bool camera_service_ready(void) { return camera_ready; }
camera_fb_t *camera_acquire(unsigned timeout) { (void)timeout; return NULL; }
void camera_release(camera_fb_t *frame) { (void)frame; }
esp_err_t camera_decode_rgb888(const camera_fb_t *frame, uint8_t *rgb, size_t n)
{ (void)frame; (void)rgb; (void)n; return ESP_FAIL; }
esp_err_t motor_init(const motion_config_t *config) { assert(motion_config_valid(config)); return ESP_OK; }
esp_err_t motor_arm(void) { ++arms; return ESP_OK; }
esp_err_t motor_reference(void) { ++references; return ESP_OK; }
esp_err_t motor_start(const int32_t target[2], uint32_t now) { (void)target; (void)now; ++moves; return ESP_OK; }
esp_err_t motor_poll(uint32_t now, bool *done) { (void)now; *done = false; return ESP_OK; }
esp_err_t motor_stop(void) { ++stops; return ESP_OK; }
void motor_position(int32_t out[2]) { out[0] = out[1] = 0; }
bool motor_busy(void) { return busy_motor; }

static void command_step(command_kind_t kind)
{
    assert(controller_submit((control_command_t){kind, MOCK_RECYCLABLE}) == ESP_OK);
    control_step();
}
static uint32_t inspect_start(void)
{
    command_step(CMD_INSPECT);
    assert(status.fsm.state == SORT_INSPECT_CAPTURE && status.vision_busy && status.inference_only);
    assert(!status.result_ready && !status.fsm.armed && !status.fsm.referenced);
    vision_request_t request;
    assert(xQueueReceive(vision_requests, &request, 0));
    return request.cycle;
}
static void vision_step(uint32_t cycle, bool captured, bool accept, esp_err_t error)
{
    vision_event_t event = {.cycle = cycle, .captured = captured, .capture_ms = 17, .inference_ms = 9,
        .error = error, .decision = {.reason = accept ? DECISION_ACCEPT : DECISION_UNKNOWN,
        .bin = accept ? BIN_RECYCLABLE : BIN_NONE, .confidence = .95f}};
    assert(xQueueSend(vision_events, &event, 0)); control_step();
}
static void no_motion(void) { assert(!arms && !references && !moves); }
int main(void)
{
    assert(controller_init() == ESP_OK);
    assert(!status.result_ready && status.decision.reason == DECISION_EMPTY);
    for (int accept = 0; accept < 2; ++accept) {
        uint32_t cycle = inspect_start();
        command_step(CMD_ARM); command_step(CMD_HOME); command_step(CMD_TRIGGER); command_step(CMD_INSPECT);
        assert(status.fsm.state == SORT_INSPECT_CAPTURE && !strcmp(status.command_result, "rejected_state"));
        vision_step(cycle, true, false, ESP_OK);
        assert(status.fsm.state == SORT_INSPECT_INFERENCE);
        command_step(CMD_ARM); command_step(CMD_INSPECT);
        vision_step(cycle, false, accept, ESP_OK);
        control_status_t observed; controller_status(&observed);
        assert(observed.fsm.state == SORT_UNHOMED && observed.result_ready && !observed.vision_busy);
        assert(observed.capture_ms == 17 && observed.inference_ms == 9);
        assert(!observed.fsm.armed && !observed.fsm.referenced);
        vision_step(cycle, false, !accept, ESP_OK);
        assert(status.decision.reason == (accept ? DECISION_ACCEPT : DECISION_UNKNOWN));
        no_motion();
    }
    for (int stage = 0; stage < 2; ++stage) {
        uint32_t old = inspect_start();
        if (stage) vision_step(old, true, false, ESP_OK);
        clock_ms += stage ? CONFIG_SORTER_INFERENCE_TIMEOUT_MS : CONFIG_SORTER_CAPTURE_TIMEOUT_MS;
        control_step();
        assert(status.fsm.state == SORT_FAULT && !status.result_ready && status.vision_busy);
        assert(status.fsm.fault == (stage ? FAULT_INFERENCE : FAULT_CAPTURE));
        command_step(CMD_RECOVER); assert(status.fsm.state == SORT_FAULT);
        vision_step(old, true, true, ESP_OK); assert(status.vision_busy);
        vision_step(old, false, true, ESP_OK);
        assert(!status.vision_busy && !status.result_ready && status.decision.bin == BIN_NONE);
        command_step(CMD_RECOVER);
        uint32_t fresh = inspect_start();
        vision_step(old, false, true, ESP_OK); assert(status.vision_busy && !status.result_ready);
        vision_step(fresh, true, false, ESP_OK); vision_step(fresh, false, true, ESP_OK);
        no_motion();
    }
    uint32_t cancelled = inspect_start(); vision_step(cancelled, true, false, ESP_OK);
    assert(controller_submit((control_command_t){CMD_ARM, MOCK_RECYCLABLE}) == ESP_OK);
    command_step(CMD_STOP);
    assert(status.fsm.fault == FAULT_STOP && !status.result_ready);
    assert(((fake_queue_t *)commands)->count == 0);
    vision_step(cancelled, false, true, ESP_OK);
    command_step(CMD_RECOVER); assert(status.fsm.state == SORT_UNHOMED);
    uint32_t failed = inspect_start(); vision_step(failed, true, false, ESP_OK);
    vision_step(failed, false, true, ESP_FAIL);
    assert(status.fsm.fault == FAULT_INFERENCE && !status.result_ready && status.decision.bin == BIN_NONE);
    command_step(CMD_RECOVER);
    failed = inspect_start(); vision_step(failed, false, true, ESP_FAIL);
    assert(status.fsm.fault == FAULT_CAPTURE && !status.result_ready && status.decision.bin == BIN_NONE);
    command_step(CMD_RECOVER);
    camera_ready = false; command_step(CMD_INSPECT);
    assert(status.fsm.state == SORT_UNHOMED && !strcmp(status.command_result, "blocked_configuration_or_hardware"));
    camera_ready = true; busy_motor = true; command_step(CMD_INSPECT);
    assert(!status.vision_busy); busy_motor = false; no_motion(); assert(stops == 5);
#if CONFIG_SORTER_INFERENCE_TFLITE
    command_step(CMD_ARM); command_step(CMD_HOME); command_step(CMD_TRIGGER);
    assert(status.fsm.state == SORT_UNHOMED && !status.vision_busy);
    no_motion();
#else
    command_step(CMD_ARM); assert(arms == 1);
    command_step(CMD_INSPECT); assert(!status.vision_busy);
    command_step(CMD_HOME); assert(references == 1);
    command_step(CMD_INSPECT); assert(status.fsm.state == SORT_IDLE && !status.vision_busy);
    command_step(CMD_TRIGGER); assert(!status.inference_only && !status.result_ready);
    vision_step(status.cycle, true, false, ESP_OK); vision_step(status.cycle, false, true, ESP_OK);
    assert(moves == 1 && status.fsm.state == SORT_ACTUATE);
#endif
    QueueHandle_t queues[] = {commands, vision_requests, vision_events};
    for (unsigned i = 0; i < 3; ++i) { fake_queue_t *q = queues[i]; free(q->data); free(q); }
    puts("PASS controller queues: disarmed inspection never arms/moves, stop/timeout/error/late results, normal sorting preserved");
}
