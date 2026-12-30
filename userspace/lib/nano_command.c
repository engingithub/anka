/* TC195. One external command identity shared by every nano unit.
 * Only the typed implant(expansion) call can execute a string binding.
 * A generic dispatch of this marker is a port error. */
void abort(void);
void anka_nano_implant_command(void){
    abort();
}
