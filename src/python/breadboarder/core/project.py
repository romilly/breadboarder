from breadboarder.author.bom import BillOfMaterials
from svg.core import GroupedDrawable, Drawable
from abc import ABC, abstractmethod


class Step(ABC):
    @abstractmethod
    def instruction(self):
        pass

    @abstractmethod
    def accept(self, visitor):
        """Call back the visitor's method for this kind of step."""


class Stage(Step):
    def accept(self, visitor):
        visitor.visit_stage(self)

    def instruction(self):
        return ''


class Part(Drawable, Step):
    def __init__(self):
        self._id = ''

    @abstractmethod
    def id_prefix(self):
        pass

    @abstractmethod
    def part_type(self):
        pass

    def set_id(self, id):
        self._id = id

    def id(self):
        return self._id

    @abstractmethod
    def description(self):
        pass

    def accept(self, visitor):
        visitor.visit_part(self)

    def full_description(self):
        return self.description()


SHOULD_HAVE_IMPLEMENTED = '%s - My subclass shold have implemented this method'


class Component(GroupedDrawable, Part):
    def __init__(self, connected_ports):
        GroupedDrawable.__init__(self)
        Part.__init__(self)
        self.connected_ports = connected_ports

    def id_prefix(self):
        raise NotImplementedError(SHOULD_HAVE_IMPLEMENTED % self)

    def description(self):
        raise NotImplementedError(SHOULD_HAVE_IMPLEMENTED % self)

    def instruction(self):
        raise NotImplementedError(SHOULD_HAVE_IMPLEMENTED % self)

    def part_type(self):
        raise NotImplementedError(SHOULD_HAVE_IMPLEMENTED % self)


class Project():
    def __init__(self):
        self._steps = []
        self._bom = BillOfMaterials()

    def bom(self):
        return self._bom

    def add(self,*steps):
        for step in steps:
            self._steps.append(step)
            step.accept(self._bom)
        return self

    def welcome(self, visitor):
        visitor.start()
        visitor.visit_project(self)
        for step in self.steps():
            visitor.take(step)
        visitor.end()

    def publish(self, *visitors):
        for visitor in visitors:
            self.welcome(visitor)

    def steps(self):
        return self._steps


class Note(Step):
    def __init__(self, text):
        self.text = text

    def accept(self, visitor):
        visitor.visit_note(self)

    def instruction(self):
        return self.text





