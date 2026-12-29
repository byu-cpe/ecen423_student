//////////////////////////////////////////////////////////////////////////////////
// tb.sv: testbench for the buttoncount module
//////////////////////////////////////////////////////////////////////////////////

// DEBOUNCE_CYCLES is passed to the design's debouncer. The Makefile sets it to
// 4 for simulation (SIM_PARAMS) so presses only need to last a few cycles.
module tb #(parameter int DEBOUNCE_CYCLES = 4)();

    logic clk, btnc, btnu;
    // Clean (bounce-free) copy of btnu, used for the expected count
    logic btnu_clean;
    logic [15:0] led;
    localparam NUM_INITIAL_TOGGLES = 11;
    localparam NUM_SECONDARY_TOGGLES = 17;
    integer error = 0;
    logic [15:0] led_d, expected_led;
    logic btnu_d;

    // buttoncount DUT
    buttoncount #(.DEBOUNCE_CYCLES(DEBOUNCE_CYCLES)) dut (.*);

    //////////////////////////////////////////////////////////////////////////////////
    // Clock Generator
    //////////////////////////////////////////////////////////////////////////////////
    always
    begin
        #5ns clk <=1;
        #5ns clk <=0;
    end

    // Always block to monitor the led output
    always_ff@(posedge clk) begin
        led_d <= led;
        if (led !== led_d) begin
            $write("[%0t] LED value: %0d", $time, led);
            if (led !== expected_led && !$isunknown(expected_led)) begin
                $display(" (Error, expected: %0d)", expected_led);
                error = error + 1;
            end else
                $display(" (Ok)");
        end
    end

    // Expected LED: the count goes up once for each press of btnu (when the
    // clean copy of btnu goes from 0 to 1), however long the button is held
    // and however much it bounces. The design's synchronizer, debouncer and
    // one shot delay the LED change by a few clock cycles, so the LED reaches
    // the expected value after the expected value changes.
    always_ff@(posedge clk) begin
        btnu_d <= btnu_clean;
        if (btnc)
            expected_led <= 0;
        else if (btnu_clean === 1'b1 && btnu_d === 1'b0)
            expected_led <= expected_led + 1;
    end

    // Task for pressing buttons. The buttons change on the falling clock edge,
    // away from the rising edge where the design samples them. Like a real
    // button, btnu bounces (one-cycle glitches) 0 to 2 times before it settles
    // and 0 or 1 times when it is released. Each press is held, then released,
    // for a fixed number of clock cycles that varies from press to press: the
    // same every run.
    task press_buttons(integer num_presses);
        for(int i = 0; i < num_presses; i++) begin
            @(negedge clk);
            for (int b = 0; b < i % 3; b++) begin
                btnu = 1;
                @(negedge clk) btnu = 0;
                @(negedge clk);
            end
            btnu = 1;
            btnu_clean = 1;
            repeat(DEBOUNCE_CYCLES + 2 + (i * 7) % 16) @(negedge clk);
            for (int b = 0; b < i % 2; b++) begin
                btnu = 0;
                @(negedge clk) btnu = 1;
                @(negedge clk);
            end
            btnu = 0;
            btnu_clean = 0;
            repeat(DEBOUNCE_CYCLES + 20 + (i * 13) % 76) @(negedge clk);
        end
    endtask

    // Task to check the count at the end of a sequence of presses
    task check_count(integer expected);
        repeat(DEBOUNCE_CYCLES + 6) @(negedge clk);
        if (led !== expected) begin
            $display("[%0t] Error: LED value %0d after the presses, expected %0d", $time, led, expected);
            error = error + 1;
        end else
            $display("[%0t] LED value %0d after the presses (Ok)", $time, led);
    endtask

    //////////////////////////////////
    // Main Test Bench Process
    //////////////////////////////////
    initial begin
        $display("===== buttoncount Testbench =====");

        // Simulate some time with no stimulus/reset
        #100ns

        // Set  defaults
        btnu = 0;
        btnu_clean = 0;
        btnc = 0;
        #100ns

        // Test Reset
        $display("[%0t] Testing Reset", $time);
        btnc = 1;
        #80ns;
        // Un reset on negative edge
        @(negedge clk)
        $display("[%0t] Release Reset", $time);
        btnc = 0;

        #1us;
        press_buttons(NUM_INITIAL_TOGGLES);
        check_count(NUM_INITIAL_TOGGLES);
        @(negedge clk) btnc = 1;
        $display("[%0t] Reset", $time);
        #80ns;
        @(negedge clk) btnc = 0;
        #1us;
        check_count(0);
        press_buttons(NUM_SECONDARY_TOGGLES);
        check_count(NUM_SECONDARY_TOGGLES);

        $display("[%0t] End of Simuation", $time);
        if (error == 0)
            $display("===== TEST PASSED =====");
        else
            $display("===== TEST FAILED with %0d errors =====", error);

        $finish;
    end

endmodule
