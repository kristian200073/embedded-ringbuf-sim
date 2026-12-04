CC = gcc
CFLAGS = -Wall -Wextra -Werror -std=c99 -O2 -fPIC
BUILD_DIR = build

# Detect OS for shared library extension and linker map flag
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Darwin)
    LIB_EXT = dylib
    MAP_FLAG = -Wl,-map,$(BUILD_DIR)/firmware.map
else
    LIB_EXT = so
    MAP_FLAG = -Wl,-Map=$(BUILD_DIR)/firmware.map
endif

TARGET_LIB = $(BUILD_DIR)/libringbuf.$(LIB_EXT)

all: $(TARGET_LIB)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(TARGET_LIB): src/ring_buffer.c src/ring_buffer.h | $(BUILD_DIR)
	$(CC) $(CFLAGS) -shared $(MAP_FLAG) -o $(TARGET_LIB) src/ring_buffer.c

clean:
	rm -rf $(BUILD_DIR)
