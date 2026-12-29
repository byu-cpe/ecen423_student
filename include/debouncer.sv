
/***************************************************************************
*
* File: debouncer.sv
*
* Author: Professor Mike Wirthlin
* Class: ECEN 423
*
* Module: debouncer
*
* Description:
*    A mechanical button "bounces" when it is pressed or released: for a few
*    milliseconds its signal switches between 0 and 1 before it settles. This
*    module filters out the bounces: its output changes to the value of its
*    input only after the input has held that value for DEBOUNCE_CYCLES clock
*    cycles in a row. Shorter pulses (bounces) are ignored.
*
*    The input must already be synchronized to the clock (connect the output
*    of a synchronizer to it).
*
*    DEBOUNCE_CYCLES: the number of clock cycles the input must be stable.
*      The default, 500,000 cycles, is 5 ms with the 100 MHz Basys3 clock: long
*      enough for a real button. Simulation uses a much smaller value (the
*      provided Makefiles set it) so a button press only lasts a few cycles.
*
****************************************************************************/
`timescale 1 ns / 100 ps

module debouncer #(parameter int DEBOUNCE_CYCLES = 500_000) (clk, rst, in, out);

    input wire logic clk;       // Global clock signal
    input wire logic rst;       // Global reset signal (the output goes to 0)
    input wire logic in;        // Synchronized input signal (may bounce)
    output logic out;           // Debounced output signal

    // Width of the counter: enough bits to count to DEBOUNCE_CYCLES-1
    localparam int COUNT_BITS = (DEBOUNCE_CYCLES > 1) ? $clog2(DEBOUNCE_CYCLES) : 1;

    // Number of cycles in a row that the input has differed from the output
    logic [COUNT_BITS-1:0] count;

    // While the input equals the output there is nothing to do, so the counter
    // stays at zero. When the input differs from the output, count the cycles:
    // once it has differed for DEBOUNCE_CYCLES cycles in a row, the output takes
    // the input's value. A bounce returns the input to the output's value before
    // the count is reached, which clears the counter.
    always_ff@(posedge clk)
        if (rst) begin
            out <= 0;
            count <= 0;
        end
        else if (in == out)
            count <= 0;
        else if (count == COUNT_BITS'(DEBOUNCE_CYCLES - 1)) begin
            out <= in;
            count <= 0;
        end
        else
            count <= count + 1;

endmodule
