from abc import ABC, abstractmethod
from xml.etree.ElementTree import Element

from breadboarder.core.units import PITCH
from svg.core import GroupedDrawable, Rectangle


class ConnectionPoint(ABC):
    """Somewhere a component's leg or a wire can connect. Each has a host and a
    portname, the name the DSL code uses for it."""

    @abstractmethod
    def location(self):
        """Where it is on the page."""

    @abstractmethod
    def describe_location(self):
        """Where it is, for an instruction."""

    @abstractmethod
    def description(self):
        """What it is, such as 'socket a1'."""

    @abstractmethod
    def wire_end(self):
        """The end a wire needs to connect here: M (male), F (female) or Clip."""

    def takes_croc_clip(self):
        return self.wire_end() == 'Clip'


class Port(ConnectionPoint):
    # the socket or pin belonging to a host that a component can be connected to
    WIRE_ENDS = {'socket': 'M', 'pin': 'F', 'pad': 'Clip'}  # the wire end each type takes
    def __init__(self, host, relative_location, portname, port_type='socket', label=None):
        self.host = host
        self.portname = portname
        self.relative_location = relative_location
        self.port_type = port_type
        self.label = portname if label is None else label  # as printed on the host

    def location(self):
        return self.host.location_of(self.relative_location)

    def describe_location(self):
        return self.host.describe_port_location(self.portname)

    def description(self):
        return '%s %s' % (self.port_type, self.label)

    def wire_end(self):
        return self.WIRE_ENDS[self.port_type]


class SocketGroup(GroupedDrawable):
    # TODO: remove fill as this is determined by port_type
    def __init__(self, center, rows, cols, alpha_labels, host, start_number=1,
                 id='sockets', fill='black', port_type='socket'):
        GroupedDrawable.__init__(self)
        self.socket_size = 2.88
        self.id = id
        for i in range(cols):
            for j in range(rows):
                socket = self.socket(fill).set_center(center.x + PITCH * i, center.y + PITCH * j)
                portname = alpha_labels[j] + self.numeric_label(i, start_number)
                host.add_port(Port(host, socket.center(), portname, port_type=port_type))
                self.add(socket)

    # TODO: use None, not -1, as flag
    def numeric_label(self, i, start_number):
        return '' if start_number == -1 else str(i + start_number)

    def socket(self, fill):
        rectangle = Rectangle(self.socket_size, self.socket_size, fill=fill, stroke=fill)
        return rectangle

    def container(self):
        return Element('g', id=self.id)
