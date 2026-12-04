#include "ring_buffer.h"
#include <string.h>

static void rb_update_state(ring_buffer_t *rb) {
    if (rb->state == RB_STATE_OVERFLOW_ERROR) {
        return; /* Latch error until explicitly cleared */
    }
    if (rb->count == 0U) {
        rb->state = RB_STATE_IDLE;
    } else if (rb->count >= RING_BUFFER_CAPACITY) {
        rb->state = RB_STATE_FULL;
    } else {
        rb->state = RB_STATE_RECEIVING;
    }
}

void rb_init(ring_buffer_t *rb) {
    if (rb == NULL) {
        return;
    }
    memset(rb->buffer, 0, sizeof(rb->buffer));
    rb->head = 0U;
    rb->tail = 0U;
    rb->count = 0U;
    rb->overflow_count = 0U;
    rb->state = RB_STATE_IDLE;
}

bool rb_push(ring_buffer_t *rb, uint8_t byte) {
    if (rb == NULL) {
        return false;
    }
    if (rb->count >= RING_BUFFER_CAPACITY) {
        rb->state = RB_STATE_OVERFLOW_ERROR;
        rb->overflow_count++;
        return false;
    }

    rb->buffer[rb->head] = byte;
    rb->head = (rb->head + 1U) % RING_BUFFER_CAPACITY;
    rb->count++;
    rb_update_state(rb);
    return true;
}

bool rb_pop(ring_buffer_t *rb, uint8_t *out_byte) {
    if (rb == NULL || out_byte == NULL || rb->count == 0U) {
        return false;
    }

    *out_byte = rb->buffer[rb->tail];
    rb->tail = (rb->tail + 1U) % RING_BUFFER_CAPACITY;
    rb->count--;
    rb_update_state(rb);
    return true;
}

void rb_clear_error(ring_buffer_t *rb) {
    if (rb == NULL) {
        return;
    }
    if (rb->state == RB_STATE_OVERFLOW_ERROR) {
        rb->state = RB_STATE_IDLE;
        rb_update_state(rb);
    }
}

rb_state_t rb_get_state(const ring_buffer_t *rb) {
    return (rb != NULL) ? rb->state : RB_STATE_OVERFLOW_ERROR;
}

size_t rb_get_count(const ring_buffer_t *rb) {
    return (rb != NULL) ? rb->count : 0U;
}
