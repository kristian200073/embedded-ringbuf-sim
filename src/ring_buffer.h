#ifndef RING_BUFFER_H
#define RING_BUFFER_H

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#define RING_BUFFER_CAPACITY 64U

typedef enum {
    RB_STATE_IDLE = 0,
    RB_STATE_RECEIVING,
    RB_STATE_FULL,
    RB_STATE_OVERFLOW_ERROR
} rb_state_t;

typedef struct {
    uint8_t buffer[RING_BUFFER_CAPACITY];
    size_t head;
    size_t tail;
    size_t count;
    rb_state_t state;
    uint32_t overflow_count;
} ring_buffer_t;

void rb_init(ring_buffer_t *rb);
bool rb_push(ring_buffer_t *rb, uint8_t byte);
bool rb_pop(ring_buffer_t *rb, uint8_t *out_byte);
void rb_clear_error(ring_buffer_t *rb);
rb_state_t rb_get_state(const ring_buffer_t *rb);
size_t rb_get_count(const ring_buffer_t *rb);

#endif /* RING_BUFFER_H */
