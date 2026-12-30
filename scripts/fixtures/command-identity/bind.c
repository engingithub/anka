typedef void (*functionptrtype)(void);
void anka_nano_implant_command(void);
struct key { functionptrtype func; const char *expansion; };
void bind_string(struct key *newsc,const char *text){
    newsc->func=anka_nano_implant_command;
    newsc->expansion=text;
}
int is_string(const struct key *newsc){
    return newsc->func==anka_nano_implant_command;
}
