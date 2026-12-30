##########################################################################
#
# sim.tcl
# Author: Mike Wirthlin
# Class: ECEN 423
#
# This .tcl script will apply the input stimulus to the buttoncount design.
#
##########################################################################

# restart the simulation at time 0
restart

# Run circuit with no input stimulus settings
run 20 ns

# Set the clock to oscillate with a period of 10 ns
add_force clk {0} {1 5} -repeat_every 10

# Run the circuit for two clock cycles
run 20 ns

# Issue a reset (btnc) an set inc (btnu) to 0
add_force btnc 1
add_force btnu 0
run 10 ns

# Set reset (btnc) back to 0
add_force btnc 0
run 10 ns

# The Makefile sets the debounce time to 4 clock cycles for simulation, so a
# press must last at least 4 clock cycles to count.

# Press btnu for twelve clock cycles: the count goes up once
add_force btnu 1
run 120 ns

# Release btnu for twelve clock cycles
add_force btnu 0
run 120 ns

# A two-cycle bounce on btnu: the debouncer ignores it and the count does not change
add_force btnu 1
run 20 ns
add_force btnu 0
run 120 ns

# Press btnu again for twelve clock cycles: the count goes up once more
add_force btnu 1
run 120 ns

# Issue a reset (btnc) for one clock cycle
add_force btnc 1
run 10 ns

# Return rst to 0
add_force btnc 0
run 50 ns

# Add additional input stimulus here
