# sort.s: benchmark. Bubble sort of an array of signed words, in place.
.data
count: .word 40
array: .word 87, -12, 45, 3, 99, -78, 23, 56, -1, 0, 64, 31, -45, 17, 8, 72
       .word -33, 91, 5, -60, 42, 11, -7, 38, 77, -25, 14, 69, -90, 26, 53, 2
       .word -18, 84, 47, -3, 61, 20, -55, 36

.text
main:
    la   s0, array
    lw   s1, count
    addi s1, s1, -1             # passes = count - 1
outer:
    blez s1, done
    mv   t0, s0                 # t0 points at array[i]
    mv   t1, s1                 # compares this pass
inner:
    lw   t2, 0(t0)
    lw   t3, 4(t0)
    ble  t2, t3, no_swap
    sw   t3, 0(t0)
    sw   t2, 4(t0)
no_swap:
    addi t0, t0, 4
    addi t1, t1, -1
    bnez t1, inner
    addi s1, s1, -1
    j    outer
done:
    li   a7, 10
    ecall
