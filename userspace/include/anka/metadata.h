#ifndef ANKA_METADATA_H
#define ANKA_METADATA_H 1
/* FM150 native byte record: 17 LE u64 words. Not a serialized capability.
 * 0 kind (0 file/1 directory), 1 anchor, 2 installation, 3 stable realm,
 * 4 object, 5 generation, 6 revision, 7 version, 8 extent present,
 * 9 byte extent, 10 namespace cut, 11 access known, 12 sec, 13 ns,
 * 14 modification known, 15 sec, 16 ns. Times may be explicitly absent.
 * All operations use a current protected carrier. Output is unchanged on
 * ordinary failure. No ambient host path, UID/GID, or numeric descriptor.
 */
#define ANKA_METADATA_BYTES 136
int anka_metadata_path_at(void *scope,const char *path,char *record);
int anka_metadata_handle(void *handle,char *record);
unsigned long anka_metadata_word(const char *record,int word);
/* Arm an exact expected file observation on a read/write handle before its
 * next native write. Refusal does not consume a previous guard. Successful
 * write consumes the guard; re-observe/re-arm for each subsequent write.
 * The record is a comparison operand, NOT authorization to write.
 */
int anka_metadata_expect(void *handle,char *record);
#endif
