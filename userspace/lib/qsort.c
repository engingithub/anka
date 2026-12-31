/* TC206. In-place max heap. No recursion, allocation or comparator state. */
#include <stdlib.h>
#include <stddef.h>

static void qs_exchange(char *a, char *b, size_t w, int cells) {
    size_t i;
    int x;
    int y;
    void *saved;
    if (cells) {
        saved = *(void **)a;
        *(void **)a = *(void **)b;
        *(void **)b = saved;
        return;
    }
    for (i = 0; i < w; i++) {
        x = anka_byte_check(a+i, 1, 2);
        y = anka_byte_check(b+i, 1, 2);
        anka_byte_check(a+i, y, 3);
        anka_byte_check(b+i, x, 3);
    }
}

static void qs_down(char *p, size_t root, size_t n, size_t w, int cells,
                    int (*cmp)(const void *, const void *)) {
    size_t child;
    while (root < n / 2) {
        child = root * 2 + 1;
        if (child+1 < n && cmp(p+child*w, p+(child+1)*w) < 0) child++;
        if (cmp(p+root*w, p+child*w) >= 0) return;
        qs_exchange(p+root*w, p+child*w, w, cells);
        root = child;
    }
}

void qsort(void *base, size_t count, size_t width,
           int (*compare)(const void *, const void *)) {
    char *p = base;
    size_t i;
    int cells = 0;
    void *item;
    if (count < 2) return;
    if (width == 0 || count > 9223372036854775807UL / width) {
        anka_byte_check(0, 1, 0);
        return;
    }
    /* Mode 6 authenticates one complete RW span. A non-plain slot
       must also pass a typed load. Recheck every access during swaps. */
    if (width == sizeof(void *)) {
        for (i = 0; i < count; i++) {
            if (anka_byte_check(p+i*width, sizeof(void *), 6)) cells = 1;
        }
    }
    if (cells) {
        for (i = 0; i < count; i++) item = *(void **)(p+i*width);
    } else {
        anka_byte_check(p, count*width, 0);
        anka_byte_check(p, count*width, 1);
    }
    i = count / 2;
    while (i > 0) {
        i--;
        qs_down(p, i, count, width, cells, compare);
    }
    i = count;
    while (i > 1) {
        i--;
        qs_exchange(p, p+i*width, width, cells);
        qs_down(p, 0, i, width, cells, compare);
    }
}
