"""Black-box перевірки текстової системи й відображення."""
import unittest
from unittest.mock import Mock
from text_system import Text, Heading, Paragraph, Link, Image, Leaf, TextBuilder


class TextTests(unittest.TestCase):
    def test_nested_document_render_and_contents(self):
        # Arrange
        builder = TextBuilder()
        heading = builder.add_heading('Main')
        section = builder.add_heading('Section', 2, parent=heading)
        builder.add_paragraph('Content', parent=section)
        builder.add_link('Source', 'https://example.org', parent=section)
        # Act
        result = builder.render()
        # Assert
        self.assertEqual(result, '# Main\n\n## Section\n\nContent\n\nSource: https://example.org')
        self.assertEqual(builder.document.table_of_contents(), 'Main\n    Section')

    def test_all_leaf_types_render(self):
        for leaf, expected in [(Paragraph('Text'), 'Text'),
                               (Link('Site', 'url'), 'Site: url'),
                               (Image('a.svg', 'Logo'), '[Зображення: Logo; файл: a.svg]')]:
            with self.subTest(leaf=type(leaf).__name__):
                self.assertEqual(leaf.render(), expected)
                self.assertEqual(str(leaf), expected)


    def test_cycles_duplicate_parent_and_wrong_type_rejected(self):
        root, child = Text(), Heading('A')
        root.add(child)
        for error, action in [(ValueError, lambda: child.add(root)),
                              (ValueError, lambda: root.add(root)),
                              (ValueError, lambda: Text().add(child)),
                              (TypeError, lambda: root.add('text'))]:
            with self.subTest(error=error), self.assertRaises(error):
                action()
        self.assertEqual(root.elements, (child,))


if __name__ == '__main__':
    unittest.main()
