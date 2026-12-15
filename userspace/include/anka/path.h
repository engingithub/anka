#ifndef ANKA_PATH_H
#define ANKA_PATH_H
/* Paths are relative to a supplied scope. Absolute paths start at the delegated
 * root, never the host root. Close returned scopes with anka_file_close(). */
void *anka_path_resolve(void *cwd, const char *path);
void *anka_path_open(void *cwd, const char *path);
int anka_path_limit(void *scope);
#endif
