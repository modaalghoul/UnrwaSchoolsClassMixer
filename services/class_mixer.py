"""Class mixing service."""
import math
import random
from typing import List, Dict
from models import Student, ClassRoom, MixedClass
from utils import convert_to_arabic_abjad, convert_section_numbers


class ClassMixerService:
    """Handles the logic for mixing classes."""

    def __init__(self):
        self.light_colors = [
            '#FFE6E6', '#E6F3FF', '#E6FFE6', '#FFF0E6', '#F0E6FF',
            '#E6FFFF', '#FFFFE6', '#FFE6F3', '#F3E6FF', '#E6F0FF'
        ]

    def mix_two_classes(
        self,
        class1: ClassRoom,
        class2: ClassRoom,
        randomize: bool = False
    ) -> Dict[str, MixedClass]:
        """
        Mix two classes into four groups.
        
        Returns a dictionary with sheet names as keys and MixedClass objects as values.
        """
        students1 = [Student(name) for name in class1.get_student_names()]
        students2 = [Student(name) for name in class2.get_student_names()]

        if randomize:
            random.shuffle(students1)
            random.shuffle(students2)

        # Split classes
        splits1 = self._split_students(students1)
        splits2 = self._split_students(students2)

        # Generate colors
        colors = random.sample(self.light_colors, min(2, len(self.light_colors)))

        # Create mixed classes
        return self._create_mixed_classes(
            class1.name, class2.name,
            splits1, splits2,
            colors
        )

    def _split_students(self, students: List[Student]) -> tuple[List[Student], List[Student]]:
        """Split students into two halves."""
        mid = math.ceil(len(students) / 2)
        return students[:mid], students[mid:]

    def _create_mixed_classes(
        self,
        class1_name: str,
        class2_name: str,
        splits1: tuple[List[Student], List[Student]],
        splits2: tuple[List[Student], List[Student]],
        colors: List[str]
    ) -> Dict[str, MixedClass]:
        """Create the four mixed class groups."""
        first_half_class1, second_half_class1 = splits1
        first_half_class2, second_half_class2 = splits2

        # Convert section numbers to Abjad letters in display names
        c1 = convert_section_numbers(class1_name)
        c2 = convert_section_numbers(class2_name)
        room1_class1_name = self._generate_sheet_name(class1_name, class1_name)
        room1_class2_name = self._generate_sheet_name(class1_name, class2_name)
        room2_class2_name = self._generate_sheet_name(class2_name, class2_name)
        room2_class1_name = self._generate_sheet_name(class2_name, class1_name)

        mixed_classes = {}

        # Room 1 - Class 1
        mixed_classes[room1_class1_name] = MixedClass(
            sheet_name=room1_class1_name,
            students=first_half_class1,
            original_class_info=f"{c1} (النصف الأول)",
            room_group=f"قاعة {c1}",
            color=colors[0] if colors else self.light_colors[0],
            full_name=f"قاعة {c1} - {c1}"
        )

        # Room 1 - Class 2
        mixed_classes[room1_class2_name] = MixedClass(
            sheet_name=room1_class2_name,
            students=second_half_class2,
            original_class_info=f"{c2} (النصف الثاني)",
            room_group=f"قاعة {c1}",
            color=colors[0] if colors else self.light_colors[0],
            full_name=f"قاعة {c1} - {c2}"
        )

        # Room 2 - Class 2
        mixed_classes[room2_class2_name] = MixedClass(
            sheet_name=room2_class2_name,
            students=first_half_class2,
            original_class_info=f"{c2} (النصف الأول)",
            room_group=f"قاعة {c2}",
            color=colors[1] if len(colors) > 1 else self.light_colors[1],
            full_name=f"قاعة {c2} - {c2}"
        )

        # Room 2 - Class 1
        mixed_classes[room2_class1_name] = MixedClass(
            sheet_name=room2_class1_name,
            students=second_half_class1,
            original_class_info=f"{c1} (النصف الثاني)",
            room_group=f"قاعة {c2}",
            color=colors[1] if len(colors) > 1 else self.light_colors[1],
            full_name=f"قاعة {c2} - {c1}"
        )

        return mixed_classes

    def _generate_sheet_name(self, room_class: str, student_class: str) -> str:
        """Generate a sheet name using Arabic abjad notation."""
        room_part = convert_to_arabic_abjad(room_class)
        student_part = convert_to_arabic_abjad(student_class, {"الصف": ""})
        return f"{room_part}-{student_part}"
