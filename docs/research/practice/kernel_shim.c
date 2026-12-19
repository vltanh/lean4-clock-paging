// SPDX-License-Identifier: GPL-2.0-only
// Single-threaded Linux v6.18 dm-bufio LRU test shim. No iterators,
// ineligible buffers, scheduler, competing client, lock or I/O.
#include <stdlib.h>
#include <stdbool.h>
#include <stddef.h>
#include <assert.h>
typedef int atomic_t;
struct list_head { struct list_head *prev,*next; };
#define INIT_LIST_HEAD(p) ((p)->prev=(p)->next=(p))
#define container_of(p,t,m) ((t *)((char *)(p)-offsetof(t,m)))
#define WARN_ON_ONCE(expr) assert(!(expr))
#define list_empty(p) ((p)->next==(p))
#define list_for_each_entry(it,head,m) for(struct list_head *_it=(head)->next; _it!=(head) && ((it)=container_of(_it,__typeof__(*(it)),m)); _it=_it->next)
static void list_add_tail(struct list_head *n,struct list_head *h){
    n->next=h;n->prev=h->prev;h->prev->next=n;h->prev=n;
}
static void list_add(struct list_head *n,struct list_head *h){list_add_tail(n,h->next);}
static void list_del(struct list_head *n){n->prev->next=n->next;n->next->prev=n->prev;}
static long long probes;
static void atomic_set(atomic_t *a,int x){*a=x;}
static int atomic_read(atomic_t *a){probes++;return *a;}
static void cond_resched(void){}
#include "decoded/kernel.inc"

struct entry { struct lru_entry node; bool in; };
static struct lru q;
static struct entry *v;
static unsigned cap;
static enum evict_result yes(struct lru_entry *e,void *c){(void)e;(void)c;return ER_EVICT;}
void shim_start(int n,int k){
    free(v);
    v=calloc(n,sizeof *v);assert(v);
    lru_init(&q);probes=0;cap=k;
}
int shim_step(int x,int mark){
    if(v[x].in){if(mark)lru_reference(&v[x].node);return -2;}
    int victim=-1;
    if(q.count==cap){
        struct lru_entry *p=lru_evict(&q,yes,NULL,true);
        assert(p);
        victim=(int)(container_of(p,struct entry,node)-v);
        assert(v[victim].in);v[victim].in=false;
    }
    lru_insert(&q,&v[x].node); v[x].in=true;
    return victim;
}
long long shim_work(void){return probes;}
