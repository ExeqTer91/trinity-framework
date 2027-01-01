/* Matrix.ai / Inner AI. Portable C99 reference. No library beyond stdint.
   One chronological stream OR the tagged adapter per instance, never both.
   Start arrays at zero. This is a predictor core, not a phone application. */
#ifndef MATRIX_INNER_AI_H
#define MATRIX_INNER_AI_H
#include <stdint.h>

static const uint8_t ia_move[464] = {
  0, 54, 117, 75, 3, 90, 118, 15, 120, 99, 6, 59, 8, 30, 9, 23,
  121, 70, 124, 195, 126, 25, 12, 70, 127, 5, 129, 122, 18, 28, 20, 35,
  135, 42, 137, 4, 11, 62, 13, 78, 128, 94, 130, 110, 19, 32, 21, 39,
  136, 45, 138, 52, 27, 58, 29, 62, 31, 66, 33, 70, 34, 74, 36, 78,
  38, 82, 40, 5, 43, 94, 44, 98, 46, 122, 48, 106, 49, 110, 51, 114,
  142, 14, 144, 59, 147, 67, 149, 16, 152, 17, 153, 83, 155, 131, 157, 91,
  159, 132, 162, 133, 164, 123, 166, 134, 168, 115, 169, 26, 56, 58, 173, 28,
  60, 62, 177, 30, 64, 66, 181, 32, 68, 70, 185, 2, 72, 74, 189, 35,
  76, 78, 193, 37, 80, 82, 197, 39, 84, 5, 201, 41, 88, 90, 205, 42,
  92, 94, 209, 1, 96, 98, 213, 45, 100, 122, 217, 47, 104, 106, 221, 4,
  108, 110, 225, 50, 112, 114, 229, 52, 53, 14, 170, 143, 57, 59, 174, 22,
  61, 15, 178, 146, 65, 67, 182, 23, 69, 16, 186, 150, 73, 75, 190, 24,
  77, 17, 194, 119, 81, 83, 198, 25, 85, 131, 202, 156, 89, 7, 206, 139,
  93, 132, 210, 160, 97, 99, 214, 10, 101, 133, 218, 163, 105, 123, 222, 141,
  109, 134, 226, 167, 113, 115, 230, 116, 230, 116, 209, 1, 185, 2, 137, 4,
  194, 119, 127, 5, 89, 7, 214, 10, 129, 122, 164, 123, 225, 125, 142, 14,
  149, 16, 155, 131, 162, 133, 174, 22, 190, 24, 206, 139, 222, 141, 118, 15,
  152, 17, 159, 132, 166, 134, 9, 23, 126, 25, 214, 140, 169, 26, 18, 28,
  8, 30, 19, 32, 20, 35, 193, 37, 21, 39, 201, 41, 135, 42, 136, 45,
  217, 47, 225, 50, 138, 52, 170, 143, 174, 145, 178, 146, 9, 148, 186, 150,
  190, 151, 126, 154, 202, 156, 206, 158, 210, 160, 214, 161, 218, 163, 222, 165,
  226, 167, 0, 54, 169, 171, 27, 58, 18, 175, 11, 62, 8, 179, 31, 66,
  19, 183, 121, 70, 185, 187, 34, 74, 20, 191, 13, 78, 124, 195, 38, 82,
  21, 199, 127, 86, 201, 203, 3, 90, 135, 207, 128, 94, 209, 211, 44, 98,
  136, 215, 129, 102, 217, 219, 48, 106, 137, 223, 130, 110, 225, 227, 51, 114,
  138, 231, 142, 55, 170, 172, 144, 59, 174, 176, 118, 63, 178, 180, 147, 67,
  9, 184, 149, 71, 186, 188, 117, 75, 190, 192, 152, 79, 194, 196, 153, 83,
  126, 200, 155, 87, 202, 204, 157, 91, 206, 208, 159, 95, 210, 212, 120, 99,
  214, 216, 162, 103, 218, 220, 164, 107, 222, 224, 166, 111, 226, 228, 168, 115
};

/* A three-byte queue ordered by next visit. Forecast before reading the key. */
static inline uint8_t ia_predict(const uint8_t q[3]) {
  return (uint8_t)(q[0] >= 116);
}
static inline int ia_observe(uint8_t q[3], uint8_t x) {
  uint8_t next;
  if (x > 1 || q[0] >= 232) return 0;
  next = ia_move[2u*q[0]+x];
  q[0]=q[1]; q[1]=q[2]; q[2]=next;
  return 1;
}

/* Asynchronous adapter, single-threaded calls. Use uint8_t a[17]={0}.
   Bytes 0..2 are fixed phase states, 3..14 are pending slots,
   15..16 hold a little-endian head. Keep h fixed at 1 or 2.
   Round r ranges from 0 to 21844. Drain after every accepted event.
   Return 1 accepted, 0 duplicate, -1 invalid, -2 stale, -3 retry later,
   -4 conflicting duplicate (first accepted value retained). */
static inline int ia_put(uint8_t a[17], uint16_t r, uint8_t d, uint8_t x, uint8_t h) {
  uint16_t head,t,gap;
  uint8_t i,j,s,v,old;
  if (r>=21845u || (d!=0 && d!=1 && d!=5) || x>1 || (h!=1 && h!=2)) return -1;
  i=(uint8_t)((3u-(h*d)%3u)%3u);
  t=(uint16_t)(3u*r+i);
  head=(uint16_t)(a[15]+256u*a[16]);
  if (t<head) return -2;
  gap=(uint16_t)(t-head);
  if (gap>=12u) return -3;
  old=a[3+gap];
  if (old) return (((old-1)&1)==x) ? 0 : -4;
  a[3+gap]=(uint8_t)(1+x);
  for(j=(uint8_t)(gap%3u);j<12;j=(uint8_t)(j+3)) {
    s=a[3+j];
    if (!s) break;
    if (s>2) continue;
    v=(uint8_t)(s-1);
    a[3+j]=(uint8_t)(3+2*(a[i]>=116)+v);
    a[i]=ia_move[2u*a[i]+v];
  }
  return 1;
}

/* Pass nonoverlapping output pointers. 0 means no contiguous result yet.
   After t=65534 start a new session and reject old session packets externally. */
static inline int ia_take(uint8_t a[17],uint16_t *t,uint8_t *x,uint8_t *y) {
  uint16_t head;
  uint8_t j,v;
  if (a[3]<3) return 0;
  v=(uint8_t)(a[3]-3);
  head=(uint16_t)(a[15]+256u*a[16]);
  *t=head; *x=(uint8_t)(v&1); *y=(uint8_t)(v>>1);
  for(j=3;j<14;++j) a[j]=a[j+1];
  a[14]=0;
  ++head;
  a[15]=(uint8_t)(head&255u); a[16]=(uint8_t)(head>>8);
  return 1;
}
#endif
