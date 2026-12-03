#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
bool tflite_quantize_rgb(const uint8_t *rgb, size_t pixels, int8_t *dst, size_t capacity,
                         float scale, int zero_point);
#ifdef __cplusplus
}
#endif
