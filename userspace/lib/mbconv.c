/* TC205. Both TC142 profiles are stateless between complete characters.
 * Keep partial sequences private, including on error and budget exhaustion. */
#include <stdlib.h>
#include <wchar.h>

size_t mbstowcs(wchar_t *out, const char *src, size_t n) {
    mbstate_t state = {0};
    const char *cursor = src;
    if (out != 0 && n == 0) return 0;
    /* A null source must never become mbrtowc's reset request. */
    if (src == 0) anka_byte_check(src, 1, 0);
    return mbsrtowcs(out, &cursor, n, &state);
}

int wctomb(char *out, wchar_t value) {
    mbstate_t state = {0};
    size_t used;
    if (out == 0) return 0;
    used = wcrtomb(out, value, &state);
    if (used == (size_t)-1) return -1;
    return (int)used;
}
