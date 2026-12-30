#ifndef WIREFRAME_H
#define WIREFRAME_H
#include <stddef.h>
#include <stdint.h>
#define WF_MAX_PAYLOAD 1024u
#define WF_MAX_RAW (WF_MAX_PAYLOAD + 2u)
#define WF_MAX_FRAME (WF_MAX_RAW + WF_MAX_RAW / 254u + 2u)
/* Returns 0 on success, -1 on invalid input or insufficient space.
 * Buffers must not overlap. The encoding includes its trailing zero. */
uint16_t wf_crc16(const uint8_t *data, size_t length);
int wf_encode(const uint8_t *data, size_t len, uint8_t *out, size_t capacity, size_t *written);
int wf_decode(const uint8_t *data, size_t len, uint8_t *out, size_t capacity, size_t *written);
#endif
