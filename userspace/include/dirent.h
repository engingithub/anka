#ifndef ANKA_DIRENT_H
#define ANKA_DIRENT_H
/* TC139 target record. DR132 has a 128-byte name; the additional byte is NUL.
 * d_type is 0 for an ordinary file, 1 for a directory. No symlink claim.
 * The returned record expires on this stream's next read, rewind or close.
 * This target currently uses a per-stream error indicator, not ambient errno. */
struct dirent { unsigned long d_ino; int d_type; char d_name[129]; };
typedef struct anka_dir DIR;
DIR *opendir(const char *path);
DIR *anka_opendir_at(void *cwd, const char *path);
struct dirent *readdir(DIR *stream);
void rewinddir(DIR *stream);
int closedir(DIR *stream);
int anka_dir_error(DIR *stream);
void anka_dir_clear_error(DIR *stream);
#endif
