/* An independent circular-list model of the all-eligible CLOCK-0 rule.
 * Hits mark an entry. All insertions are immediately before the cursor.
 * This userspace model has no kernel dependencies. Use page numbers 0..Kmax. */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
typedef struct Entry {
    struct Entry *prev, *next;
    bool resident, referenced;
} Entry;
typedef struct {
    int limit, size;
    Entry *cursor;
    long long misses;
} Ring;
static void touch(Ring *r, Entry *e) {
    if (e->resident) { e->referenced=true; return; }
    r->misses++;
    if (r->size==r->limit) {
        Entry *x=r->cursor;
        while (x->referenced) {
            x->referenced=false;
            x=x->next;
        }
        r->cursor=x->next==x ? NULL : x->next;
        x->next->prev=x->prev;
        x->prev->next=x->next;
        x->resident=false;
        r->size--;
    }
    e->referenced=false;
    e->resident=true;
    if (r->cursor==NULL) {
        e->next=e->prev=r->cursor=e;
    } else {
        e->next=r->cursor;
        e->prev=r->cursor->prev;
        e->next->prev=e->prev->next=e;
    }
    r->size++;
}
int main(void) {
    int m,M,len;
    while (scanf("%d%d%d",&m,&M,&len)==3) {
        assert(m>0 && m<=M && M<1000000 && len>=0);
        Ring a={.limit=m}, b={.limit=M};
        Entry *sm=calloc(M+1,sizeof *sm), *lg=calloc(M+1,sizeof *lg);
        if (!sm || !lg) return 1;
        for(int i=0;i<len;i++) {
            int x;
            if(scanf("%d",&x)!=1 || x<0 || x>M) return 2;
            touch(&a,&sm[x]); touch(&b,&lg[x]);
        }
        printf("%lld %lld\n",a.misses,b.misses); fflush(stdout);
        free(sm);free(lg);
    }
    return 0;
}
