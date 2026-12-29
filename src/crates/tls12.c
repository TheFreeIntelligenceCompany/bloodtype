// Calls a libssl function that src/crates/tls12.blood found with dlsym, one entry for each shape
// of C signature. Blood allows calls of raw addresses only where every caller declares it.
#include <stddef.h>
#include <stdint.h>

#define AT(result, ...) ((result (*)(__VA_ARGS__))(uintptr_t)at)
#define P(x) ((void *)(uintptr_t)(x))

int bloodtype_c_init(uint64_t at, uint64_t options) { return AT(int, uint64_t, const void *)(options, NULL); }
void bloodtype_c_void0(uint64_t at) { AT(void, void)(); }
void bloodtype_c_void1(uint64_t at, uint64_t a) { AT(void, void *)(P(a)); }
void bloodtype_c_void3(uint64_t at, uint64_t a, uint64_t b, uint64_t c) { AT(void, void *, void *, void *)(P(a), P(b), P(c)); }
uint64_t bloodtype_c_ptr0(uint64_t at) { return (uint64_t)(uintptr_t)AT(void *, void)(); }
uint64_t bloodtype_c_ptr1(uint64_t at, uint64_t a) { return (uint64_t)(uintptr_t)AT(void *, void *)(P(a)); }
int bloodtype_c_int1(uint64_t at, uint64_t a) { return AT(int, void *)(P(a)); }
int bloodtype_c_int2(uint64_t at, uint64_t a, uint64_t b) { return AT(int, void *, void *)(P(a), P(b)); }
uint64_t bloodtype_c_item(uint64_t at, uint64_t list, int i) { return (uint64_t)(uintptr_t)AT(void *, void *, int)(P(list), i); }
int bloodtype_c_code(uint64_t at, uint64_t a, int code) { return AT(int, void *, int)(P(a), code); }
int bloodtype_c_text(uint64_t at, uint64_t a, const void *text) { return AT(int, void *, const char *)(P(a), text); }
int64_t bloodtype_c_ctrl(uint64_t at, uint64_t a, int command, int64_t number, const void *text) {
    return AT(long, void *, int, long, void *)(P(a), command, (long)number, (void *)text);
}
int bloodtype_c_put(uint64_t at, uint64_t a, const void *data, int n) { return AT(int, void *, const void *, int)(P(a), data, n); }
int bloodtype_c_get(uint64_t at, uint64_t a, void *data, int n) { return AT(int, void *, void *, int)(P(a), data, n); }
uint64_t bloodtype_c_random(uint64_t at, uint64_t a, void *data, uint64_t n) { return AT(size_t, void *, void *, size_t)(P(a), data, (size_t)n); }
