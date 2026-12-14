from abc import abstractmethod

from breadboarder.core.step_visitor import StepVisitor


class Formatter(StepVisitor):
    @abstractmethod
    def heading(self, text, level=1):
        raise NotImplementedError()

    @abstractmethod
    def para(self, *lines):
        raise NotImplementedError()

    @abstractmethod
    def image(self, caption, location):
        raise NotImplementedError()

    def take(self, step):
        step.accept(self)

    @abstractmethod
    def new_page(self):
        raise NotImplementedError()


class NullFormatter(Formatter):
    def new_page(self):
        pass

    def para(self, *lines):
        pass

    def image(self, caption, location):
        pass

    def heading(self, text, level=1):
        pass


class MarkdownFormatter(Formatter):
    def __init__(self, writer):
        self.writer = writer
        self.step_count = 1

    def heading(self, text, level=1):
        self.newline(2)
        for i in range(level):
            self.writer.write('#')
        self.writer.write(' ')
        self.writer.write(text)
        self.newline(2)

    def para(self, *lines):
        self.newline(2)
        self.writer.writelines(lines)
        self.newline(2)

    def image(self, caption, location):
        self.newline(2)
        self.writer.write('![%s](%s)' % (caption, location))
        self.newline(2)

    def visit_part(self, part):
        self.writer.write('\n%d: %s\n' % (self.step_count, part.instruction()))
        self.step_count += 1

    def visit_note(self, note):
        self.writer.write('\nI> %s\n' % note.instruction())

    def new_page(self):
        self.writer.write('\n{pagebreak}\n')

    def newline(self, count=1):
        for i in range(count):
            self.writer.write('\n')

