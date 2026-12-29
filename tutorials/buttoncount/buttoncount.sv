// This timescale statement indicates that each time tick of the simulator
// is 1 nanosecond and the simulator has a precision of 100 picoseconds. This 
// is used for simulation and all of your SystemVerilog files should have 
// this statement at the top.
`timescale 1 ns / 100 ps 

/***************************************************************************
*
* File: buttoncount.sv
*
* Author: Professor Mike Wirthlin
*
* Module: buttoncount
*
* Description:
*    The up button (btnu) goes through a synchronizer, a debouncer and a
*    one shot, which provides a one cycle signal every time the button is
*    pressed. This signal is used to increment a counter that is displayed
*    on the LEDs. The center button (btnc) is used as a synchronous reset.
*
*    DEBOUNCE_CYCLES is the number of clock cycles the button must stay at
*    a new value before the debouncer passes it on: 500,000 (5 ms at
*    100 MHz) on the board. The Makefile sets it to 4 for simulation.
*
*    This module is used to help students review their RTL design skills and
*    get the design tools working.
*
****************************************************************************/

module buttoncount #(parameter int DEBOUNCE_CYCLES = 500_000) (
        input logic clk,
        input logic btnc,
        input logic btnu,
        output logic [15:0] led
    );

    // The internal 16-bit count signal.
    logic [15:0] count_i;
    // The increment counter output from the one shot module
    logic inc_count;
    logic btnu_sync;
    // The debounced button
    logic btnu_debounced;
    // reset signal
    logic rst;

    // Assign the 'rst' signal to button c
    assign rst = btnc;

    // Instance the synchronizer
    synchronizer sync (.clk(clk), .in(btnu), .out(btnu_sync));

    // Instance the debouncer: it ignores the bounces of the mechanical button
    debouncer #(.DEBOUNCE_CYCLES(DEBOUNCE_CYCLES)) deb (.clk(clk), .rst(rst), .in(btnu_sync),
        .out(btnu_debounced));

    // Instance the OneShot module
    oneshot os (.clk(clk), .rst(rst), .in(btnu_debounced), .os(inc_count));

    // 16-bit Counter. Increments once each time button is pressed.
    //
    // This is an exmaple of a 'sequential' statement that will synthesize flip-flops
    // as well as the logic for incrementing the count value.
    //
    //  CODING STANDARD: Every "segment/block" of your RTL code must have at least
    //  one line of white space between it and the previous and following block. Also,
    //  ALL always blocks must have a coment.
    always_ff@(posedge clk)
        if (rst)
            count_i <= 0;
        else if (inc_count)
            count_i <= count_i + 1;

    // Assign the 'led' output the value of the internal count_i signal.
    assign led = count_i;

endmodule
