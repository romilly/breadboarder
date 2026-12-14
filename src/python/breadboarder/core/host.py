from abc import abstractmethod

from breadboarder.core.project import Part
from svg.core import GroupedDrawable


class Host(GroupedDrawable, Part):
    def instruction(self):
        return 'Take a %s (%s)' % (self.description(),self.id())

    def __init__(self):
        GroupedDrawable.__init__(self)
        self._ports = {}
        self.add_components()

    @abstractmethod
    def add_components(self):
        pass

    def add_port(self, port):
        self._ports[port.portname] = port

    def port_names(self):
        return self._ports.keys()

    def ports(self):
        return self._ports.values()

    def __getitem__(self, item):
        return self._ports[item]

    def has_port(self, name):
        return name in self._ports

    def nearest_port(self, point, limit):
        """The port nearest point, if any is closer than limit; otherwise None."""
        best, best_distance = None, limit
        for port in self._ports.values():
            distance = (port.location() - point).r()
            if distance < best_distance:
                best, best_distance = port, distance
        return best

    def describe_port_location(self, port_name):
        return self.id()+' '+self[port_name].description()