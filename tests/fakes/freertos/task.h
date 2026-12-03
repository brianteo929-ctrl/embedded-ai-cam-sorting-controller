#pragma once
#include <stdint.h>
typedef void *TaskHandle_t;
enum { eSetBits };
int xTaskCreate(void (*task)(void *), const char *name, unsigned stack, void *arg, unsigned priority, TaskHandle_t *handle);
int xTaskNotify(TaskHandle_t handle, uint32_t value, int action);
int xTaskNotifyWait(uint32_t clear_entry, uint32_t clear_exit, uint32_t *value, unsigned ticks);
unsigned uxTaskGetStackHighWaterMark(TaskHandle_t handle);
void vTaskDelay(unsigned ticks);
