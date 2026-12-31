"""Pass-off script for the Register File lab. Run it with `make passoff_check`
(checks only) or `make passoff_submit` (checks, then tags and pushes)."""
import pathlib
import sys

sys.dont_write_bytecode = True  # don't cache bytecode in the resources directory
resources_path = pathlib.Path(__file__).resolve().parent.parent / "resources" / "passoff"
sys.path.append(str(resources_path))

import repo_test
import test_suite_423

assignment_path = pathlib.Path(__file__).resolve().parent

required_files = [
    "regfile.sv",
    "sim.tcl",
    "regfile_schematic.png",
    "regfile_top/datapath.sv",
    "regfile_top/absolute.s",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path, start_date="01/13/2027")
    tester.add_required_tracked_files(required_files)
    tester.add_testbench_rule(".", ["regfile.sv"])
    tester.add_makefile_rule("synth", ".", ["regfile.sv"], ["work/synth.log", "work/synth.dcp", "work/synth_utilization.rpt"])
    # The register file must be built from distributed RAM (LUTs), not flip-flops:
    # LUTs used as distributed RAM, and fewer than 1000 flip-flops (a 32x32
    # register file built from flip-flops needs 1024 of them).
    tester.add_report_check(".", "work/synth_utilization.rpt",
                            r"\|\s*LUT as Distributed RAM\s*\|\s*[1-9]\d*\s*\|",
                            "Distributed RAM: LUT as Distributed RAM > 0",
                            "Your register file was not built from distributed RAM (see 'LUT as Distributed RAM' in work/synth_utilization.rpt)")
    tester.add_report_check(".", "work/synth_utilization.rpt",
                            r"\|\s*Register as Flip Flop\s*\|\s*\d{1,3}\s*\|",
                            "Distributed RAM: fewer than 1000 flip-flops",
                            "Your register file uses 1000 or more flip-flops: its registers were built from flip-flops, not distributed RAM (see 'Register as Flip Flop' in work/synth_utilization.rpt)")
    # Exercise 4: the single-step processor
    tester.add_testbench_rule("regfile_top", ["datapath.sv"])
    # Build the bitstream with your absolute.s (the TAs download it)
    tester.add_makefile_rule("synth PROGRAM=absolute", "regfile_top", [], ["work/synth.log", "work/synth.dcp"])
    tester.add_makefile_rule("implement PROGRAM=absolute", "regfile_top", ["work/synth.dcp"], ["work/implement.log", "work/design.bit", "work/implement.dcp", "work/utilization.rpt"])
    tester.run_tests()
    tester.exit_with_status()


if __name__ == "__main__":
    main()
