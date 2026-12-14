from unittest import TestCase

from hamcrest import assert_that, contains_exactly

from breadboarder.core.breadboard import Breadboard
from breadboarder.core.project import Note, Stage
from breadboarder.core.step_visitor import StepVisitor


class RecordingVisitor(StepVisitor):
    def __init__(self):
        self.visits = []

    def visit_part(self, part):
        self.visits.append(('part', part))

    def visit_note(self, note):
        self.visits.append(('note', note))

    def visit_stage(self, stage):
        self.visits.append(('stage', stage))


class StepDispatchTest(TestCase):
    def test_each_step_calls_back_the_visitor_method_for_its_kind(self):
        breadboard, note, stage = Breadboard(), Note('Hello'), Stage()
        visitor = RecordingVisitor()
        for step in (breadboard, note, stage):
            step.accept(visitor)
        assert_that(visitor.visits, contains_exactly(
            ('part', breadboard), ('note', note), ('stage', stage)))

    def test_a_visitor_ignores_kinds_of_step_it_does_not_handle(self):
        for step in (Breadboard(), Note('Hello'), Stage()):
            step.accept(StepVisitor())
