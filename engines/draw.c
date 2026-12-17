#include "mmc_core.c"
// Pilot batches have at most 4096 words, all in lane zero.
void draw(uint64_t seed, int count, double *out) {
    mmc_state_t state;
    for (int i=0; i<count; i++) {
        if (i%4096==0) {
            mmc_init(&state,seed,(i/4096)%2048);
            state.s += (uint64_t)i*state.gamma;
        }
        out[i]=(mmc_next_u64(&state)>>11)*0x1p-53;
    }
}
