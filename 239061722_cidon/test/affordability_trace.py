"""Capture affordability execution paths for coverage and concolic testing."""

import dis
import sys

from decision.risk_decision import assess_repayment_affordability


INSTRUCTIONS = list(dis.get_instructions(assess_repayment_affordability))
JUMPS = {
    jump.offset: (following.offset, jump.argval)
    for jump, following in zip(INSTRUCTIONS, INSTRUCTIONS[1:])
    if jump.opname.startswith("POP_JUMP")
}
JUMP_NUMBERS = {offset: number for number, offset in enumerate(JUMPS, 1)}
EDGES = {
    (JUMP_NUMBERS[offset], "next" if target == targets[0] else "jump")
    for offset, targets in JUMPS.items()
    for target in targets
}
_collectors = []


def capture(action):
    """Return the action result, executed lines and ordered affordability traces."""
    lines, paths = set(), []
    previous_trace = sys.gettrace()
    previous_opcodes = sys._getframe().f_trace_opcodes

    def trace_calls(frame, event, arg):
        if event != "call" or frame.f_code is not assess_repayment_affordability.__code__:
            return None
        pending = None
        path = []

        def trace_call(inner_frame, inner_event, inner_arg):
            nonlocal pending
            if inner_event == "line":
                # The local trace is installed by the first line event.
                inner_frame.f_trace_opcodes = True
                for collector_lines, _ in _collectors:
                    collector_lines.add(inner_frame.f_lineno)
            elif inner_event == "opcode":
                offset = inner_frame.f_lasti
                if pending is not None:
                    mode = "next" if offset == JUMPS[pending][0] else "jump"
                    path.append((JUMP_NUMBERS[pending], mode))
                pending = offset if offset in JUMPS else None
            elif inner_event == "return":
                for _, collector_paths in _collectors:
                    collector_paths.append(tuple(path))
            return trace_call

        return trace_call

    outermost = not _collectors
    _collectors.append((lines, paths))
    if outermost:
        # Python 3.12 needs an active opcode-enabled frame before settrace.
        if sys.version_info[:2] == (3, 12):
            sys._getframe().f_trace_opcodes = True
        sys.settrace(trace_calls)
    try:
        result = action()
    finally:
        _collectors.pop()
        if outermost:
            sys.settrace(previous_trace)
            sys._getframe().f_trace_opcodes = previous_opcodes
    return result, lines, paths
