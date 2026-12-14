from unittest import TestCase

from hamcrest import assert_that, equal_to, is_, none

from breadboarder.core.breadboard import Breadboard
from breadboarder.core.units import PITCH
from svg.point import Point


class HostPortsTest(TestCase):
    def setUp(self):
        self.breadboard = Breadboard()

    def test_says_whether_it_has_a_port_of_a_given_name(self):
        assert_that(self.breadboard.has_port('a1'), is_(True))
        assert_that(self.breadboard.has_port('z99'), is_(False))

    def test_finds_its_port_nearest_a_point_within_a_limit(self):
        a1 = self.breadboard['a1'].location()
        near = a1 + Point(PITCH * 0.4, 0)
        assert_that(self.breadboard.nearest_port(near, PITCH).portname, equal_to('a1'))

    def test_finds_no_port_when_none_is_within_the_limit(self):
        far = self.breadboard['a1'].location() + Point(-10 * PITCH, -10 * PITCH)
        assert_that(self.breadboard.nearest_port(far, PITCH), is_(none()))
