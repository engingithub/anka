#ifndef ANKA_GLOB_INTERNAL_H
#define ANKA_GLOB_INTERNAL_H
#include <dirent.h>
/* DR132 status before closing the temporary traversal scope. */
DIR *anka_opendir_checked(const char *path,int *error);
#endif
