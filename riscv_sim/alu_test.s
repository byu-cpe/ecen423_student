# alu_test.s: every register-register and register-immediate instruction,
# plus lui and auipc. Each result is stored in the 'results' array, so a
# wrong result shows up as a memory difference at its address.
.data
results: .space 160

.text
    la   s0, results
    li   t0, 0x80000005         # negative operand (lui + addi)
    li   t1, 0x7ffffff3         # large positive operand
    li   t2, -7
    li   t3, 35                 # shift amount > 31: only the low 5 bits (3) count

    add  a0, t0, t1
    sw   a0, 0(s0)
    sub  a0, t0, t1             # overflows
    sw   a0, 4(s0)
    and  a0, t0, t1
    sw   a0, 8(s0)
    or   a0, t0, t2
    sw   a0, 12(s0)
    xor  a0, t1, t2
    sw   a0, 16(s0)
    slt  a0, t0, t1             # signed: negative < positive -> 1
    sw   a0, 20(s0)
    sltu a0, t0, t1             # unsigned: 0x80000005 > 0x7ffffff3 -> 0
    sw   a0, 24(s0)
    sll  a0, t2, t3
    sw   a0, 28(s0)
    srl  a0, t0, t3
    sw   a0, 32(s0)
    sra  a0, t0, t3
    sw   a0, 36(s0)

    addi  a0, t1, -2048
    sw    a0, 40(s0)
    andi  a0, t0, 0x7f0
    sw    a0, 44(s0)
    ori   a0, t0, -16
    sw    a0, 48(s0)
    xori  a0, t1, -1            # bitwise not
    sw    a0, 52(s0)
    slti  a0, t2, -6
    sw    a0, 56(s0)
    sltiu a0, t2, -6            # -7 and -6 compared as large unsigned numbers
    sw    a0, 60(s0)
    slli  a0, t2, 31
    sw    a0, 64(s0)
    srli  a0, t2, 4
    sw    a0, 68(s0)
    srai  a0, t2, 1
    sw    a0, 72(s0)
    lui   a0, 0xfedcb
    sw    a0, 76(s0)
    auipc a0, 0x1
    sw    a0, 80(s0)
    add   zero, t0, t1          # writes to x0 are ignored
    sw    zero, 84(s0)

    li   a7, 10
    ecall
