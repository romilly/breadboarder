"""Characterization tests: how each kind of step is published."""
from unittest import TestCase

from hamcrest import assert_that, contains_string, equal_to, has_length, is_not

from breadboarder.author.book_maker import make_book
from breadboarder.author.illustrator import Illustrator
from breadboarder.author.pubwriters import MockPublicationWriter
from breadboarder.core.breadboard import Breadboard
from breadboarder.core.components import Wire
from breadboarder.core.project import Note, Project, Stage
from breadboarder.publishing.editor import Editor
from breadboarder.publishing.formatters import MarkdownFormatter

DOCUMENT = 'manuscript/test.md'


def a_project_with_every_kind_of_step():
    breadboard = Breadboard()
    wire = Wire('red', breadboard['a1'], breadboard['a5'])
    project = Project().add(breadboard, Note('Check the wire'), Stage(), wire)
    return project, breadboard, wire


def formatted(*steps):
    writer = MockPublicationWriter('manuscript', 'test')
    formatter = MarkdownFormatter(writer)
    for step in steps:
        formatter.take(step)
    writer.close()
    return writer[DOCUMENT]


class StepPublishingTest(TestCase):
    def test_parts_are_numbered_instructions_notes_are_notes_and_stages_write_nothing(self):
        project, breadboard, wire = a_project_with_every_kind_of_step()
        assert_that(formatted(*project.steps()), equal_to(
            '\n1: %s\n' % breadboard.instruction() +
            '\nI> Check the wire\n' +
            '\n2: %s\n' % wire.instruction()))

    def test_project_gives_each_part_an_id_and_leaves_other_steps_out_of_the_bom(self):
        project, breadboard, wire = a_project_with_every_kind_of_step()
        assert_that(breadboard.id(), is_not(equal_to('')))
        assert_that(wire.id(), is_not(equal_to('')))
        listed = [item for key in project.bom().sorted_keys() for item in project.bom()[key]]
        assert_that(listed, has_length(2))

    def test_illustrator_draws_parts_and_ignores_notes_and_stages(self):
        project, breadboard, wire = a_project_with_every_kind_of_step()
        illustrator = Illustrator()
        for step in project.steps():
            illustrator.take(step)
        assert_that(list(illustrator.xml), has_length(2))

    def test_editor_inserts_a_picture_at_each_stage_when_asked(self):
        writer = MockPublicationWriter('manuscript', 'test')
        project = Project().add(Note('One'), Stage(), Note('Two'), Stage())
        make_book(project, writer, options=Editor.PicturePerStage)
        assert_that(writer[DOCUMENT], contains_string('![Figure 2]'))
        assert_that(writer[DOCUMENT], is_not(contains_string('![Figure 3]')))
