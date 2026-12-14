from abc import ABC, abstractmethod


class ProjectVisitor(ABC):
    def start(self):
        pass

    @abstractmethod
    def visit_project(self, project):
        pass

    @abstractmethod
    def take(self, step):
        pass

    @abstractmethod
    def end(self):
        pass
