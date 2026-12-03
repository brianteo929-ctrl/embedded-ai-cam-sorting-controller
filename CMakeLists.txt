# The following five lines of boilerplate have to be in your project's
# CMakeLists in this exact order for cmake to work correctly
cmake_minimum_required(VERSION 3.22)

if(SORTER_TFLITE_MODEL_DIR)
    list(APPEND EXTRA_COMPONENT_DIRS "${SORTER_TFLITE_MODEL_DIR}")
endif()
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
if(SORTER_TFLITE_MODEL_DIR)
    idf_build_set_property(DEPENDENCIES_LOCK "${CMAKE_BINARY_DIR}/dependencies.lock")
endif()
project(embedded_ai_cam_sorting_controller)
