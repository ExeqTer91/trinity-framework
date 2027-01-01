/* Build with cc -std=c99 -Wall -Wextra -pedantic check.c -o check */
#include "inner_ai.h"
#include <stdio.h>
#include <string.h>

#define CHECK(test) do { if (!(test)) { fprintf(stderr,"Mismatch on line %d\n",__LINE__);return 1; } } while (0)

int main(void) {
  const char input[]="111010000111001100011011100010101001010111001110";
  const char truth[]="000000000000000000000010100010101001010111001110";
  const uint8_t expected[4][3]={{70,78,70},{128,42,106},{20,159,91},{15,37,97}};
  const uint8_t order[2][3]={{0,5,1},{0,1,5}};
  uint8_t q[3]={0},x,y,h;
  uint16_t t;
  int i,b;
  for (i=0;i<48;i++) {
    CHECK(ia_predict(q)==truth[i]-'0');
    CHECK(ia_observe(q,(uint8_t)(input[i]-'0')));
    if (i%12==11) CHECK(memcmp(q,expected[i/12],3)==0);
  }
  CHECK(!ia_observe(q,2) && memcmp(q,expected[3],3)==0);
  for (h=1;h<=2;h++) {
    uint8_t a[17]={0};
    CHECK(ia_put(a,4,0,1,h)==-3);
    CHECK(ia_put(a,0,3,1,h)==-1);
    for (b=0;b<48;b+=12) {
      for (i=b+11;i>=b;i--) {
        uint8_t d=order[h-1][i%3];
        uint8_t v=(uint8_t)(input[i]-'0');
        CHECK(ia_put(a,(uint16_t)(i/3),d,v,h)==1);
        CHECK(ia_put(a,(uint16_t)(i/3),d,v,h)==0);
        CHECK(ia_put(a,(uint16_t)(i/3),d,(uint8_t)(1-v),h)==-4);
        if (i>b) CHECK(!ia_take(a,&t,&x,&y));
      }
      for (i=b;i<b+12;i++) {
        CHECK(ia_take(a,&t,&x,&y));
        CHECK(t==i && x==input[i]-'0' && y==truth[i]-'0');
      }
      CHECK(!ia_take(a,&t,&x,&y));
      CHECK(ia_put(a,(uint16_t)(b/3),0,1,h)==-2);
      CHECK(memcmp(a,expected[b/12],3)==0);
    }
  }
  puts("48 forecasts and both reversed-block schedules passed.");
  return 0;
}
