#ifndef ANKA_NANO_SIGNALS_H
#define ANKA_NANO_SIGNALS_H 1
#include <anka/terminal.h>
/* TC193. Only a trusted terminal launch supplies the descriptor. */
int anka_nano_terminal_start(unsigned long work_attempts);
int anka_nano_interrupt_begin(anka_sighandler_t handler);
int anka_nano_interrupt_end(void);
int anka_nano_resize_block(int block);
#endif
