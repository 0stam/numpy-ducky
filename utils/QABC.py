from abc import ABC, ABCMeta

from PySide6.QtWidgets import QWidget


class QABCMeta(ABCMeta, type(QWidget)):
    pass


class AbstractWidget(ABC, metaclass=QABCMeta):
    pass
