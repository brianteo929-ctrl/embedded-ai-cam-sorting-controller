#include "tflite_pixels.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>

int main(void)
{
    const uint8_t rgb[] = {0,0,0, 255,255,255, 255,0,0, 0,255,0, 0,0,255, 128,128,128};
    int8_t out[6] = {0};
    assert(tflite_quantize_rgb(rgb, 6, out, 6, 1.0f/255.0f, -128));
    const int expected[] = {-128,127,-52,22,-99,0};
    for (int i = 0; i < 6; ++i) assert(out[i] == expected[i]);
    assert(tflite_quantize_rgb(rgb, 6, out, 6, 0.0026060438249260187f, -128));
    assert(out[0] == -128 && out[1] == 127 && out[2] == -13 && out[3] == 97 && out[4] == -84 && out[5] == 65);
    assert(!tflite_quantize_rgb(NULL, 6, out, 6, .01f, 0));
    assert(!tflite_quantize_rgb(rgb, 6, NULL, 6, .01f, 0));
    assert(!tflite_quantize_rgb(rgb, 0, out, 0, .01f, 0));
    assert(!tflite_quantize_rgb(rgb, 6, out, 5, .01f, 0));
    assert(!tflite_quantize_rgb(rgb, 65537, out, 65537, .01f, 0));
    const float invalid[] = {0, -1, NAN, INFINITY, 1e-30f, 2};
    for (unsigned i = 0; i < sizeof(invalid)/sizeof(invalid[0]); ++i)
        assert(!tflite_quantize_rgb(rgb, 6, out, 6, invalid[i], 0));
    assert(!tflite_quantize_rgb(rgb, 6, out, 6, .01f, -129));
    assert(!tflite_quantize_rgb(rgb, 6, out, 6, .01f, 128));
    puts("PASS TFLite pixel conversion: RGB order, grayscale, quantization, clipping, invalid buffers/scales");
}
