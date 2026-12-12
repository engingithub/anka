struct Node;
struct Node { int value; struct Node *next; };
struct Item { char name[8]; int *value; };
struct Group { int count; struct Item items[2]; struct Node *head; };
int read_node(struct Node *p){return p->value;}
int *borrow(struct Group *g){return g->items[1].value;}
int main(){
    int value=42;
    struct Node first={17,0};
    struct Node second={.value=25,.next=&first};
    struct Group a={.items[1].name="Anka",.items[1].value=&value,.head=&second};
    struct Group b=a;
    struct Group c;
    struct Node list[2]={{1,0},{2,0}};
    int *pointers[2]={&value,0};
    c=b;
    c=c;
    list[0]=list[1];
    if(c.count!=0){return 1;}
    if(c.items[0].value!=0){return 2;}
    if(c.items[1].name[0]!=65){return 3;}
    if(c.items[1].name[4]!=0){return 4;}
    if(*borrow(&c)!=42){return 5;}
    if(read_node(c.head)+read_node(c.head->next)!=42){return 6;}
    if(list[0].value!=2){return 7;}
    if(*pointers[0]!=42){return 8;}
    if(sizeof(c)!=96){return 9;}
    if(sizeof(c.items)!=64){return 10;}
    if(sizeof(c.items[1].name)!=8){return 11;}
    if(sizeof(list)!=64){return 12;}
    if(sizeof(pointers)!=32){return 13;}
    if(sizeof(c.items+0)!=16){return 14;}
    return 0;
}
