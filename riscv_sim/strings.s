# strings.s: benchmark. Copies a string one byte at a time, converting
# lower-case letters to upper case and counting the vowels (in a0).
.data
text:   .asciz "the quick brown fox jumps over the lazy dog while the processor counts every byte it touches"
vowels: .asciz "AEIOU"
.align 2
upper:  .space 128

.text
main:
    la   s0, text
    la   s1, upper
    la   s2, vowels
    li   a0, 0
next_char:
    lbu  t0, 0(s0)
    beqz t0, end
    li   t1, 'a'
    blt  t0, t1, store
    li   t1, 'z'
    bgt  t0, t1, store
    addi t0, t0, -32            # to upper case
store:
    sb   t0, 0(s1)
    mv   t2, s2                 # is it a vowel?
vowel_loop:
    lbu  t3, 0(t2)
    beqz t3, not_vowel
    beq  t3, t0, is_vowel
    addi t2, t2, 1
    j    vowel_loop
is_vowel:
    addi a0, a0, 1
not_vowel:
    addi s0, s0, 1
    addi s1, s1, 1
    j    next_char
end:
    sb   zero, 0(s1)
    li   a7, 10
    ecall
