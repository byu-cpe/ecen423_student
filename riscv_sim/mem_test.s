# mem_test.s: byte, halfword and word loads and stores, signed and unsigned.
.data
src:  .word 0x8badf00d, 0x12345678, 0xff7f80fe
dst:  .space 64

.text
    la   s0, src
    la   s1, dst
    lw   t0, 0(s0)
    sw   t0, 0(s1)
    lb   t0, 0(s0)              # 0x0d -> 0x0000000d
    sw   t0, 4(s1)
    lb   t0, 1(s0)              # 0xf0 -> sign-extended
    sw   t0, 8(s1)
    lbu  t0, 1(s0)              # 0xf0 -> zero-extended
    sw   t0, 12(s1)
    lh   t0, 2(s0)              # 0x8bad -> sign-extended
    sw   t0, 16(s1)
    lhu  t0, 2(s0)
    sw   t0, 20(s1)
    lh   t0, 4(s0)
    sw   t0, 24(s1)
    lw   t1, 8(s0)
    sb   t1, 28(s1)             # stores only the low byte
    sb   t1, 29(s1)
    sh   t1, 30(s1)
    sh   t1, 34(s1)
    lb   t0, -1(s1)             # negative offset (last byte of src)
    sw   t0, 36(s1)
    lw   t2, 28(s1)
    sw   t2, 40(s1)
    li   a7, 10
    ecall
