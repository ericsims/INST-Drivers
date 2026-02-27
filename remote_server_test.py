#!/usr/bin/env python3

import pyvisa

visa_rm = pyvisa.ResourceManager('10.10.0.1:5000@proxy')
inst = visa_rm.open_resource('GPIB0::8::INSTR')
inst.control_ren(1)

print(f"reading: {inst.read()}")