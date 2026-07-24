"""Student and Class data models."""
from dataclasses import dataclass
from typing import List


@dataclass
class Student:
    """Represents a student with their name."""
    name: str

    def __str__(self) -> str:
        return self.name


@dataclass
class ClassRoom:
    """Represents a classroom with students."""
    name: str
    students: List[Student]

    @property
    def student_count(self) -> int:
        """Get the number of students in the class."""
        return len(self.students)

    def get_student_names(self) -> List[str]:
        """Get list of student names."""
        return [student.name for student in self.students]


@dataclass
class MixedClass:
    """Represents a mixed class result."""
    sheet_name: str
    students: List[Student]
    original_class_info: str
    room_group: str
    color: str
    full_name: str

    @property
    def student_count(self) -> int:
        """Get the number of students in the mixed class."""
        return len(self.students)
