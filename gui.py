#!/usr/bin/env python3

import pyvisa
import asyncio
import threading

print("loading gui library...")
from nicegui import app, ui

class INST_8842A:

    def __init__(self, visa_rm: pyvisa.ResourceManager, resource_name: str) -> None:
        self.visa_rm = visa_rm
        self.visa_resource_name = resource_name
        self.inst: pyvisa.Instrument = None
        self.lock = threading.Lock()
        
        self.modes = [
            ('V DC',        'F1'),
            ('V AC',        'F2'),
            ('Ω (2wire)',   'F3'),
            ('Ω (4wire)',   'F4'),
            ('A DC',        'F5'),
            ('A AC',        'F6'),
        ]

        self.display_value = ''
        self.voltage = None
        self.mode = None
        self.range = None
    
    def connect(self):
        self.inst = self.visa_rm.open_resource(self.visa_resource_name, timeout=0.5)

    def gen_gui(self):
        with ui.card():
            with ui.row():
                ui.markdown('HP 8842A DMM')
            ui.separator()
            with ui.row().classes('w-full border'):
                ui.label('voltage').classes('text-xl').bind_text_from(self, 'display_value')
            with ui.row().classes('w-full'):
                ui.toggle({index: name for index, (name,_) in enumerate(self.modes)}).props('full-width').on_value_change(self.gui_set_mode)
            with ui.row().classes('w-full'):
                    ui.toggle({
                        1: '20 Ω/mV',
                        2: '200 Ω/mV',
                        3: '2 kΩ/V',
                        4: '20 kΩ/V',
                        5: '200 kΩ/V',
                        6: '2000 kΩ/V',
                        7: '2 MΩ',
                        }).props('full-width')
                    
    
        ui.timer(1.0, self.gui_update)

    async def gui_update(self):
        await asyncio.get_event_loop().run_in_executor(None, self.get_voltage)
        
    def gui_set_mode(self, e):
        try:
            with self.lock:
                self.inst.write(self.modes[e.value][1])
                print(e.value)
        except:
            pass
    
    def get_voltage(self):
        try:
            with self.lock:
                self.display_value = str(float(self.inst.query('?')))[:8]
        except:
            pass

@ui.page('/')
def init():
    print("connecting to visa resource manager...")
    visa_rm = pyvisa.ResourceManager('10.10.0.1:5000@proxy')
    
    print("connecting to instruments...")
    inst1 = INST_8842A(visa_rm, 'GPIB0::8::INSTR')
    inst1.connect()

    print("starting server...")
    inst1.gen_gui()


if __name__ in ['__main__', '__mp_main__']:
    app.on_startup(init)
    ui.run(title='Instrument Control', dark=True, show=False)


