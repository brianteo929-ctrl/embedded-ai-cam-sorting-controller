#include "tflite_pixels.h"
#include <math.h>

bool tflite_quantize_rgb(const uint8_t *rgb, size_t pixels, int8_t *dst, size_t capacity,
                         float scale, int zero_point)
{
    if (!rgb || !dst || !pixels || pixels > 256 * 256 || capacity != pixels ||
        !isfinite(scale) || scale < 1e-6f || scale > 1.0f || zero_point < -128 || zero_point > 127)
        return false;
    for (size_t i = 0; i < pixels; ++i) {
        const uint8_t *p = rgb + 3 * i;
        float gray = (0.299f * p[0] + 0.587f * p[1] + 0.114f * p[2]) / 255.0f;
        float value = roundf(gray / scale) + zero_point;
        dst[i] = value <= -128 ? -128 : value >= 127 ? 127 : (int8_t)value;
    }
    return true;
}
