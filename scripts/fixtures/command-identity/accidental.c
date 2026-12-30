typedef void (*functionptrtype)(void);
void anka_nano_implant_command(void);
int main(void){
    functionptrtype command=anka_nano_implant_command;
    command();
    return 1;
}
