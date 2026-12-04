#include "inference.h"
#include "sorter_model.h"
#include "tflite_pixels.h"
#include "waste_labels.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "sdkconfig.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/micro/schema/schema_generated.h"
#include <cmath>
#include <cstring>
#include <new>

#if CONFIG_SORTER_MOTOR_HARDWARE || CONFIG_SORTER_MODEL_VALIDATED || CONFIG_SORTER_ALLOW_MOCK_MOTION
#error "Raw TFLite pilot requires simulated motors and disabled motion validation gates"
#endif
static_assert(SORTER_MODEL_WIDTH == 96 && SORTER_MODEL_HEIGHT == 96 && SORTER_MODEL_CHANNELS == 1,
              "Only the audited grayscale classification pilot is supported");
static_assert(SORTER_MODEL_LABEL_COUNT >= 3 && SORTER_MODEL_LABEL_COUNT <= DETECTION_LIMIT,
              "Invalid classification label count");
static_assert(SORTER_MODEL_ARENA_BYTES <= 512 * 1024, "Model RAM budget exceeded");
static tflite::MicroMutableOpResolver<5> resolver;
alignas(tflite::MicroInterpreter) static uint8_t interpreter_storage[sizeof(tflite::MicroInterpreter)];
static tflite::MicroInterpreter *interpreter;
static TfLiteTensor *input, *output;
static bool attempted;
static esp_err_t initialization = ESP_FAIL;

static void report_prediction(const char *sample, uint32_t invoke_ms)
{
    size_t best = 0;
    bool tied = false;
    for (size_t i = 1; i < SORTER_MODEL_LABEL_COUNT; ++i) {
        if (output->data.int8[i] > output->data.int8[best]) { best = i; tied = false; }
        else if (output->data.int8[i] == output->data.int8[best]) tied = true;
    }
    const float confidence = (int(output->data.int8[best]) - output->params.zero_point) * output->params.scale;
    ESP_LOGI("TFLITE_OBS", "sample=%s label=%s confidence=%.6f tied=%u invoke_ms=%u "
             "arena_used=%u arena_reserved=%u internal_free=%u internal_largest=%u "
             "internal_min=%u psram_free=%u psram_min=%u",
             sample, sorter_model_labels[best], double(confidence), unsigned(tied), unsigned(invoke_ms),
             unsigned(interpreter->arena_used_bytes()), unsigned(SORTER_MODEL_ARENA_BYTES),
             unsigned(heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT)),
             unsigned(heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT)),
             unsigned(heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT)),
             unsigned(heap_caps_get_free_size(MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT)),
             unsigned(heap_caps_get_minimum_free_size(MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT)));
}

static bool labels_valid()
{
    bool background = false, unknown = false, multiple = false;
    for (size_t i = 0; i < SORTER_MODEL_LABEL_COUNT; ++i) {
        const char *label = sorter_model_labels[i];
        if (!waste_label_known(label)) return false;
        for (size_t j = 0; j < i; ++j)
            if (!std::strcmp(label, sorter_model_labels[j])) return false;
        background |= !std::strcmp(label, "background");
        unknown |= !std::strcmp(label, "unknown");
        multiple |= !std::strcmp(label, "multiple_items");
    }
    return background && unknown && multiple;
}
static bool tensor_valid(const TfLiteTensor *tensor, const int *dims, int count,
                         size_t bytes, float scale, int zero)
{
    if (!tensor || tensor->type != kTfLiteInt8 || !tensor->data.int8 || !tensor->dims ||
        tensor->dims->size != count || tensor->bytes != bytes ||
        !std::isfinite(tensor->params.scale) || tensor->params.scale != scale ||
        tensor->params.zero_point != zero) return false;
    for (int i = 0; i < count; ++i) if (tensor->dims->data[i] != dims[i]) return false;
    return true;
}
extern "C" esp_err_t inference_validate(void)
{
    if (attempted) return initialization;
    attempted = true;
    if (!labels_valid() || sorter_model_size > 512 * 1024) return initialization;
    flatbuffers::Verifier verifier(sorter_model_data, sorter_model_size);
    if (!tflite::VerifyModelBuffer(verifier)) return initialization;
    const tflite::Model *model = tflite::GetModel(sorter_model_data);
    if (model->version() != TFLITE_SCHEMA_VERSION || !model->subgraphs() || model->subgraphs()->size() != 1)
        return initialization;
    if (resolver.AddConv2D() != kTfLiteOk || resolver.AddDepthwiseConv2D() != kTfLiteOk ||
        resolver.AddMean() != kTfLiteOk || resolver.AddFullyConnected() != kTfLiteOk ||
        resolver.AddSoftmax() != kTfLiteOk) return initialization;
    auto *arena = static_cast<uint8_t *>(heap_caps_aligned_alloc(16, SORTER_MODEL_ARENA_BYTES,
                                                               MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT));
    if (!arena) return initialization = ESP_ERR_NO_MEM;
    interpreter = new (interpreter_storage) tflite::MicroInterpreter(model, resolver, arena, SORTER_MODEL_ARENA_BYTES);
    if (interpreter->AllocateTensors() != kTfLiteOk || interpreter->inputs_size() != 1 || interpreter->outputs_size() != 1)
        return initialization;
    input = interpreter->input(0); output = interpreter->output(0);
    const int in_dims[] = {1, SORTER_MODEL_HEIGHT, SORTER_MODEL_WIDTH, 1};
    const int out_dims[] = {1, SORTER_MODEL_LABEL_COUNT};
    if (!tensor_valid(input, in_dims, 4, SORTER_MODEL_WIDTH * SORTER_MODEL_HEIGHT,
                      SORTER_MODEL_INPUT_SCALE, SORTER_MODEL_INPUT_ZERO) ||
        !tensor_valid(output, out_dims, 2, SORTER_MODEL_LABEL_COUNT,
                      SORTER_MODEL_OUTPUT_SCALE, SORTER_MODEL_OUTPUT_ZERO)) return initialization;
    ESP_LOGI("tflite", "arena_used=%u arena_reserved=%u PSRAM; arming disabled",
             unsigned(interpreter->arena_used_bytes()), unsigned(SORTER_MODEL_ARENA_BYTES));
    std::memcpy(input->data.int8, sorter_model_test_input, input->bytes);
    const int64_t started = esp_timer_get_time();
    if (interpreter->Invoke() != kTfLiteOk) return initialization;
    const uint32_t invoke_ms = (esp_timer_get_time() - started) / 1000;
    for (size_t i = 0; i < SORTER_MODEL_LABEL_COUNT; ++i) {
        const int expected = static_cast<int8_t>(sorter_model_test_output[i]);
        if (std::abs(int(output->data.int8[i]) - expected) > 1) {
            ESP_LOGE("tflite", "Known-vector self-test failed at output %u", unsigned(i));
            return initialization;
        }
    }
    ESP_LOGI("tflite", "Known-vector self-test PASS (1 int8 step tolerance), inference_ms=%u",
             unsigned(invoke_ms));
    report_prediction("known_vector", invoke_ms);
    return initialization = ESP_OK;
}
extern "C" void inference_dimensions(unsigned *width, unsigned *height)
{
    *width = SORTER_MODEL_WIDTH; *height = SORTER_MODEL_HEIGHT;
}
extern "C" const char *inference_backend(void) { return "tflite_classification_pilot"; }
extern "C" const char *inference_model_version(void) { return SORTER_MODEL_VERSION; }
extern "C" esp_err_t inference_run(const uint8_t *rgb, unsigned width, unsigned height,
                                  mock_case_t scenario, inference_result_t *out)
{
    (void)scenario;
    if (!out) return ESP_ERR_INVALID_ARG;
    *out = {};
    out->output = INFERENCE_CLASSIFICATION;
    if (!rgb || width != SORTER_MODEL_WIDTH || height != SORTER_MODEL_HEIGHT) return ESP_ERR_INVALID_ARG;
    if (inference_validate() != ESP_OK) return initialization;
    if (!tflite_quantize_rgb(rgb, width * height, input->data.int8, input->bytes,
                            input->params.scale, input->params.zero_point)) return ESP_ERR_INVALID_ARG;
    const int64_t started = esp_timer_get_time();
    if (interpreter->Invoke() != kTfLiteOk) return ESP_FAIL;
    const uint32_t invoke_ms = (esp_timer_get_time() - started) / 1000;
    for (size_t i = 0; i < SORTER_MODEL_LABEL_COUNT; ++i) {
        float value = (int(output->data.int8[i]) - output->params.zero_point) * output->params.scale;
        if (!std::isfinite(value) || value < 0 || value > 1) return ESP_FAIL;
        out->items[i] = {sorter_model_labels[i], value};
    }
    out->count = SORTER_MODEL_LABEL_COUNT;
    report_prediction("camera", invoke_ms);
    return ESP_OK;
}
