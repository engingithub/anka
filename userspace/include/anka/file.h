/* GF130-R1 protected intrinsics. No integer descriptor or ambient pathname.
 * void *anka_file_ref(int op, void *scope);
 * int anka_file_io(int op, void *handle, char *bytes, int count);
 * These two names retain the GF130 compiler-intrinsic bridge. TC134 ordinary
 * protected calls now have eight argument lanes; this file ABI is unchanged.
 * A result is valid only until the next file operation; result queries preserve it.
 */
/* Reference operations: 0 supplied scope, 1 exclusive create+open, 2 open.
 * I/O operations: 3 close, 4 read, 5 write, 7 observe unresolved outcome.
 * Result fields: 0 status, 1 effect, 2 count, 3 EOF, 4 revision, 5 request.
 * Status: 0 OK, 1 authority, 2 range, 3 busy, 4 conflict, 5 capacity,
 *         6 backend, 7 uncertain. Effect: 0 no publication, 1 committed, 2 unknown.
 * Enum declarations/macros are not required by this minimal header.
 */
int anka_file_result(int field){return syscall(28,field,0,0);}
void *anka_file_scope(){return anka_file_ref(0,0);}
void *anka_file_create(void *scope){return anka_file_ref(1,scope);}
void *anka_file_open(void *scope){return anka_file_ref(2,scope);}
int anka_file_close(void *handle){return anka_file_io(3,handle,0,0);}
