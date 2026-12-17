/* TH141: TC140 static storage is instantiated per protected execution context.
 * Link this module once. All TUs in that context use the same protected lvalue.
 * Retirement invalidates aliases through the existing static-scope machinery.
 */
static int anka_errno_value;
int *__anka_errno_location(void) { return &anka_errno_value; }
