"""TC214. Prepare the pinned nano sources before any editor preprocessing."""
from anka_nano_command_port import main_port, port
from test_anka110_c32_runtime import require


def editor_sources(files, attempts):
    sources = main_port(port(files, attempts))

    def change(unit, before, after):
        path = 'src/'+unit+'.c'
        source = sources[path]
        require(source.count(before)==1, ('review nano port',path,before))
        sources[path] = source.replace(before,after)

    # Use target declarations. External execution is unavailable on this
    # profile. Never create a placeholder wait header or invent wait results.
    for unit in ('files','text'):
        change(unit,b'#include <sys/wait.h>',
               b'#ifdef HAVE_SYS_WAIT_H\n#include <sys/wait.h>\n#endif')
    for unit in ('files','rcfile'):
        change(unit,b'#include "prototypes.h"',
               b'#include "prototypes.h"\n#include <anka/nano_paths.h>')
    change('chars',b'#include <string.h>',b'#include <string.h>\n#include <strings.h>')

    # A private object provides the distinct skip identity. Neither the
    # comparison nor the return needs an integer converted into a pointer.
    change('files', b'#define SKIPTHISFILE  (char *)-1',
           b'static char anka_skip_file;\n#define SKIPTHISFILE  (&anka_skip_file)')

    # BUFSIZ is a runtime policy. Sample once and keep the original
    # close/flush paths even if no copy buffer can be obtained.
    change('files', b'char buf[BUFSIZ];',
           b'int capacity = BUFSIZ;\n\tchar *buf = NULL;')
    change('files', b'\tdo {\n\t\tcharsread = fread(buf, 1, BUFSIZ, inn);',
           b'\tif (capacity > 0)\n\t\tbuf = malloc(capacity);\n'
           b'\tif (!buf)\n\t\tretval = -1;\n'
           b'\twhile (buf) {\n\t\tcharsread = fread(buf, 1, capacity, inn);')
    change('files', b'\t} while (charsread > 0);\n\n\tif (fclose(inn)',
           b'\t\tif (!charsread)\n\t\t\tbreak;\n\t}\n\tif (buf)\n\t\tfree(buf);\n\n\tif (fclose(inn)')
    change('winio', b'char multibyte[MB_CUR_MAX];', b'char multibyte[MB_LEN_MAX];')

    # Expose a real loop exit to AnkaCC's return analysis.
    change('chars', b'\t\tif (pointer == head)\n\t\t\treturn NULL;\n\n'
           b'\t\tpointer = head + step_left(head, pointer - head);\n\t}\n}',
           b'\t\tif (pointer == head)\n\t\t\tbreak;\n\n'
           b'\t\tpointer = head + step_left(head, pointer - head);\n\t}\n\treturn NULL;\n}')
    change('text', b"\t\tif (*text != ' ')\n\t\t\treturn white_count;",
           b"\t\tif (*text != ' ')\n\t\t\tbreak;")
    change('text', b'\t\ttext++;\n\t}\n}', b'\t\ttext++;\n\t}\n\treturn white_count;\n}')
    change('winio', b'\t\t\treturn current_chunk;\n\t\t}\n\n\t\tstart_col = end_col;\n\t\tcurrent_chunk++;\n\t}\n}',
           b'\t\t\tbreak;\n\t\t}\n\n\t\tstart_col = end_col;\n\t\tcurrent_chunk++;\n\t}\n\treturn current_chunk;\n}')
    return sources
