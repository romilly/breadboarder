"""Characterization tests for placing parts on hosts."""
from pathlib import Path
from unittest import TestCase
from xml.etree.ElementTree import tostring

from hamcrest import assert_that, equal_to

from breadboarder.core.breadboard import Breadboard
from breadboarder.core.components import Crystal, Diode, DiskCapacitor, LED, Resistor, Wire
from breadboarder.core.cp2102 import CP2102
from breadboarder.core.explorer import Explorer
from breadboarder.core.pico import Pico
from breadboarder.core.project import Project

GOLDEN = Path(__file__).parents[1] / 'data' / 'two_pin'


def two_pin_components():
    """Each kind of two-pin component, laid flat and turned, by golden file name."""
    breadboard = Breadboard()
    flat, turned = (breadboard['a1'], breadboard['a5']), (breadboard['a10'], breadboard['e10'])
    makers = {
        'diode': lambda ports: Diode('1N4148', *ports),
        'resistor': lambda ports: Resistor('220R', '5%', *ports),
        'crystal': lambda ports: Crystal('16MHz', *ports),
        'led': lambda ports: LED('red', *ports),
        'capacitor': lambda ports: DiskCapacitor('100nF', *ports),
    }
    for name, make in makers.items():
        yield name + '-flat', make(flat)
        yield name + '-turned', make(turned)


def svg_of(component):
    return tostring(component.element()).decode('utf-8')


class WireTest(TestCase):
    def setUp(self):
        self.breadboard = Breadboard()

    def test_a_wire_between_sockets_is_a_male_to_male_jumper(self):
        wire = Wire('red', self.breadboard['a1'], self.breadboard['a5'])
        assert_that((wire.description(), wire.id_prefix()), equal_to(('Red Jumper Wire (M-M)', 'JW')))

    def test_a_wire_from_a_pin_is_female_at_that_end(self):
        wire = Wire('blue', CP2102()['DTR'], self.breadboard['j1'])
        assert_that((wire.description(), wire.id_prefix()), equal_to(('Blue Jumper Wire (F-M)', 'JW')))

    def test_a_wire_from_a_pad_is_a_croc_clip_lead(self):
        wire = Wire('green', Explorer()['PAD_3V3'], self.breadboard['j2'])
        assert_that((wire.description(), wire.id_prefix()), equal_to(('Green Croc-clip Lead (Clip-M)', 'CL')))

    def test_a_wire_to_a_pico_pin_ends_like_one_to_its_socket(self):
        wire = Wire('black', Pico(self.breadboard['c5'])['GP15'], self.breadboard['j3'])
        assert_that((wire.description(), wire.id_prefix()), equal_to(('Black Jumper Wire (M-M)', 'JW')))


class TwoPinComponentTest(TestCase):
    def test_each_two_pin_component_draws_as_it_did(self):
        for name, component in two_pin_components():
            with self.subTest(name):
                assert_that(svg_of(component), equal_to((GOLDEN / (name + '.svg')).read_text()))


class ResistorInAProjectTest(TestCase):
    def test_a_resistor_added_to_a_project_is_numbered_listed_and_placed(self):
        breadboard = Breadboard()
        resistor = Resistor('220R', '5%', breadboard['a1'], breadboard['a5'])
        project = Project().add(breadboard, resistor)
        assert_that(project.bom()['Resistor'], equal_to([resistor]))
        assert_that(resistor.instruction(), equal_to(
            'Connect a Resistor R1: 220R 5% (Red Red Brown Gold) from BB1 socket a1 to BB1 socket a5'))
