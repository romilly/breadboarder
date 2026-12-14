from abc import ABC


class StepVisitor(ABC):
    """Does something with each kind of step. A step calls back the method for its
    kind (double dispatch); by default each does nothing, so a visitor handles only
    the kinds it cares about."""

    def visit_part(self, part):
        pass

    def visit_note(self, note):
        pass

    def visit_stage(self, stage):
        pass
