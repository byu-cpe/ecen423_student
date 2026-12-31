# fib.s: benchmark. Recursive Fibonacci: fib(N) with function calls and
# the stack. The result is left in a0 and stored at 'result'.
.eqv N 15
.data
result: .word 0

.text
main:
    li   a0, N
    jal  ra, fib
    la   t0, result
    sw   a0, 0(t0)
    li   a7, 10
    ecall

# a0 = fib(a0)
fib:
    li   t0, 2
    blt  a0, t0, fib_done       # fib(0) = 0, fib(1) = 1
    addi sp, sp, -12
    sw   ra, 8(sp)
    sw   s0, 4(sp)
    sw   s1, 0(sp)
    mv   s0, a0
    addi a0, s0, -1
    jal  ra, fib                # fib(n-1)
    mv   s1, a0
    addi a0, s0, -2
    jal  ra, fib                # fib(n-2)
    add  a0, a0, s1
    lw   s1, 0(sp)
    lw   s0, 4(sp)
    lw   ra, 8(sp)
    addi sp, sp, 12
fib_done:
    ret
